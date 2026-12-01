"""The Python executor enforces Spec 02 §5.2: no prelude, no network, a time
limit, a memory limit, a captured stdout, the last exception line. It is also
a sandbox (REVIEW-2 M-6): no host files, no surviving processes, seeded
randomness, and a dead zygote costs one program, not the job."""
from __future__ import annotations

import os
import time
import uuid
from pathlib import Path

import pytest

from olympiad_data.tool_records.pyexec import MEMORY_BYTES, RLIMITS, PyExecutor


@pytest.fixture(scope="module")
def ex():
    with PyExecutor(workers=2, timeout=3.0) as e:
        yield e


def test_prints_value(ex):
    r = ex.run("import math\nprint(math.gcd(84, 36))")
    assert (r.rc, r.out, r.err, r.exc) == (0, "12\n", "", "")


def test_no_prelude_missing_import_fails(ex):
    # the zygote preloads math; the body's namespace must still not have it
    r = ex.run("print(math.gcd(84, 36))")
    assert r.rc == 1 and r.exc == "NameError: name 'math' is not defined"


def test_state_does_not_leak_between_programs(ex):
    ex.run("import math\nmath.gcd = lambda a, b: 999\nprint(1)")
    r = ex.run("import math\nprint(math.gcd(84, 36))")
    assert r.out == "12\n"


def test_network_is_unreachable(ex):
    assert ex.isolation != "none", "this host must provide an empty network namespace"
    r = ex.run("import socket\nsocket.create_connection(('1.1.1.1', 80), timeout=2)\nprint('connected')")
    assert r.rc == 1 and "connected" not in r.out and r.exc.startswith("OSError")


def test_timeout(ex):
    r = ex.run("while True:\n    pass")
    assert r.rc == "timeout"


def test_memory_limit(ex):
    r = ex.run("x = [0] * (10 ** 10)\nprint(1)")
    assert r.rc == 1 and r.exc.startswith("MemoryError")


def test_stderr_is_captured_not_ok(ex):
    r = ex.run("import sys\nsys.stderr.write('x')\nprint(1)")
    assert r.err == "x" and not r.ok


def test_stdin_is_empty(ex):
    # a body must never read the zygote's protocol pipe
    r = ex.run("print(input())")
    assert r.rc == 1 and r.exc.startswith("EOFError")
    assert ex.run("print(2)").out == "2\n"


def test_run_many_keeps_order(ex):
    outs = ex.run_many([f"print({i} * {i})" for i in range(50)])
    assert [o.out for o in outs] == [f"{i * i}\n" for i in range(50)]


# --- REVIEW-2 M-6: the executor is a security boundary (the RL stack runs
# model-written programs through it). Each test below failed on the
# network-only executor that M-6 measured.

def _marker_pids(marker: str) -> list:
    """Host pids whose argv contains `marker` (the host sees into every sandbox pid namespace)."""
    pids = []
    for d in os.listdir("/proc"):
        if not d.isdigit():
            continue
        try:
            with open(f"/proc/{d}/cmdline", "rb") as f:
                argv = f.read()
        except (FileNotFoundError, ProcessLookupError):
            continue  # the process ended while we scanned
        if marker.encode() in argv:
            pids.append(int(d))
    return pids


def test_digest_records_the_isolation(ex):
    f = ex.digest_fields
    assert f["isolation"] == "bwrap" and f["missing_isolation"] == []
    assert set(f["namespaces"]) >= {"user", "mnt", "pid", "net", "ipc", "uts"}


def test_host_files_are_not_readable(ex, tmp_path):
    # REVIEW-2 M-6 probe "read /etc/hostname and the home directory"
    secret = tmp_path / "secret.txt"
    secret.write_text("host secret\n")
    targets = [str(secret), "/etc/hostname", str(Path.home() / ".bashrc"), str(Path.home() / ".ssh")]
    body = ("import os\n"
            f"for p in {targets!r}:\n"
            "    try:\n"
            "        print(p, 'READ', open(p).read()[:20] if os.path.isfile(p) else os.listdir(p))\n"
            "    except OSError as e:\n"
            "        print(p, 'DENIED', type(e).__name__)\n")
    r = ex.run(body)
    assert r.rc == 0, r
    lines = r.out.splitlines()
    assert len(lines) == len(targets) and all(" DENIED " in ln for ln in lines), r.out


def test_host_paths_are_not_writable(ex, tmp_path):
    # REVIEW-2 M-6 probe "wrote /tmp/claude-1000/r2/PWNED_PYEXEC". A host /tmp
    # path resolves into the sandbox's private /tmp, so the host file must not
    # appear; a path outside /tmp must fail outright.
    sentinel = tmp_path / "sentinel"
    sentinel.mkdir()
    in_tmp = sentinel / "PWNED"
    outside = Path.home() / f"PWNED_PYEXEC_{uuid.uuid4().hex}"
    try:
        r = ex.run(f"import os\nos.makedirs({str(sentinel)!r}, exist_ok=True)\n"
                   f"open({str(in_tmp)!r}, 'w').write('x')\n"
                   f"open({str(outside)!r}, 'w').write('x')\nprint('wrote')")
        assert r.rc == 1 and r.exc.startswith("OSError") and "wrote" not in r.out, r
        assert not in_tmp.exists() and not outside.exists()
    finally:
        if outside.exists():  # only on a broken sandbox; do not leave the probe in $HOME
            outside.unlink()


def test_only_tmp_is_writable(ex):
    body = ("for p in ['/probe', '/dev/probe', '/usr/probe', '/proc/probe', '/tmp/probe']:\n"
            "    try:\n        open(p, 'w').write('x')\n        print(p, 'WROTE')\n"
            "    except OSError as e:\n        print(p, 'DENIED')")
    r = ex.run(body)
    assert r.out.splitlines() == ["/probe DENIED", "/dev/probe DENIED", "/usr/probe DENIED",
                                  "/proc/probe DENIED", "/tmp/probe WROTE"], r


def test_private_workdir_is_writable_and_wiped(ex):
    r = ex.run("import os\nopen('scratch.txt', 'w').write('x')\nprint(os.getcwd(), sorted(os.listdir('.')))")
    assert r.rc == 0 and r.out == "/tmp ['scratch.txt']\n", r
    r = ex.run("import os\nprint(sorted(os.listdir('.')), sorted(os.listdir('/tmp')))")
    assert r.out == "[] []\n", r


def test_rlimits_are_set(ex):
    r = ex.run("import resource as R\nprint([R.getrlimit(getattr(R, k))[0] for k in "
               "('RLIMIT_NPROC', 'RLIMIT_FSIZE', 'RLIMIT_NOFILE', 'RLIMIT_CORE', 'RLIMIT_AS')])")
    assert r.out == f"[{RLIMITS['RLIMIT_NPROC']}, {RLIMITS['RLIMIT_FSIZE']}, {RLIMITS['RLIMIT_NOFILE']}, 0, {MEMORY_BYTES}]\n"


def test_only_the_result_pipe_is_open(ex):
    body = ("import os\nopen_fds = []\nfor fd in range(1024):\n    try:\n        os.fstat(fd)\n"
            "    except OSError:\n        continue\n    open_fds.append((fd, os.readlink(f'/proc/self/fd/{fd}')))\n"
            "print([fd for fd, what in open_fds if fd > 3 and what != '/dev/urandom'])\n"
            "print([what for fd, what in open_fds if fd < 3])")
    r = ex.run(body)
    assert r.out == "[]\n['/dev/null', '/dev/null', '/dev/null']\n", r


_BACKGROUND = """import os, subprocess, sys, time
# a plain child, a setsid child, and a double-forked setsid grandchild: none may outlive the program
subprocess.Popen([sys.executable, '-c', 'import time; time.sleep(30)', '{m}-a'])
subprocess.Popen([sys.executable, '-c', 'import time; time.sleep(30)', '{m}-b'], start_new_session=True)
if os.fork() == 0:
    os.setsid()
    if os.fork() == 0:
        os.execv(sys.executable, [sys.executable, '-c', {late_code!r}, '{m}-c'])
    os._exit(0)
time.sleep(0.5)
print('spawned')
{tail}"""


@pytest.mark.parametrize("tail", ["", "while True:\n    pass"], ids=["completes", "times_out"])
def test_background_processes_do_not_survive(tmp_path, tail):
    # REVIEW-2 M-6 probe "a background process wrote PWNED_LATE after the timeout"
    marker = f"pyexec-bg-{uuid.uuid4().hex}"
    late = tmp_path / "PWNED_LATE"
    with PyExecutor(workers=1, timeout=2.0) as e:
        late_code = f"import time; time.sleep(3); open({str(late)!r}, 'w').write('late')"
        r = e.run(_BACKGROUND.format(m=marker, late_code=late_code, tail=tail))
        assert r.rc == (0 if not tail else "timeout"), r
        assert _marker_pids(marker) == [], "a process the body started outlived its program"
        assert e.run("print(3)").out == "3\n"
        time.sleep(4.0)  # past the late write
    assert not late.exists()
    assert _marker_pids(marker) == []


def test_random_is_seeded(ex):
    body = "import random\nprint(random.random(), random.randint(0, 10 ** 9))"
    runs = [ex.run(body).out for _ in range(3)] + [o.out for o in ex.run_many([body] * 4)]
    assert len(set(runs)) == 1 and runs[0], runs
    with PyExecutor(workers=1, timeout=3.0) as other:  # a fresh zygote gives the same value
        assert other.run(body).out == runs[0]


def test_numpy_and_sympy_random_are_seeded(ex):
    pytest.importorskip("numpy")
    body = ("import numpy, sympy\nfrom sympy.core.random import randint\n"
            "print(numpy.random.rand(), randint(0, 10 ** 9), sympy.Dummy().dummy_index)")
    first = ex.run(body)
    assert first.rc == 0, first
    with PyExecutor(workers=1, timeout=3.0) as other:
        assert [ex.run(body).out, other.run(body).out] == [first.out, first.out]


def test_body_that_kills_its_zygote_is_a_per_program_failure():
    # REVIEW-2 M-6: "a body that kills its zygote kills the replacement too,
    # and ExecutorError aborts the whole admission job"
    killer = "import os\nos.kill(os.getppid(), 9)"
    bodies = [killer, "print(1)", killer, killer, "print(2)", "import sympy\nprint(sympy.factor('x**2-1'))"]
    with PyExecutor(workers=2, timeout=3.0) as e:
        res = e.run_many(bodies)
        assert [r.rc for r in res] == ["executor_died", 0, "executor_died", "executor_died", 0, 0], res
        assert all(r.exc.startswith("ExecutorDied: ") for r in res if r.rc == "executor_died")
        assert [r.out for r in res if r.rc == 0] == ["1\n", "2\n", "(x - 1)*(x + 1)\n"]
        assert e.respawns == 3
        assert e.run("print(4)").out == "4\n"


def test_body_that_kills_every_process_is_a_per_program_failure(ex):
    r = ex.run("import os, signal\nos.kill(-1, signal.SIGKILL)")
    assert r.rc == "executor_died", r
    assert ex.run("print(5)").out == "5\n"


def test_stopped_zygote_is_a_per_program_failure():
    with PyExecutor(workers=1, timeout=1.0) as e:
        r = e.run("import os, signal\nos.kill(os.getppid(), signal.SIGSTOP)\nprint(1)")
        assert r.rc == "executor_died" and "unresponsive" in r.exc, r
        assert e.run("print(6)").out == "6\n"


def test_forked_copy_of_the_body_gives_no_second_result(ex):
    r = ex.run("import os\npid = os.fork()\nif pid:\n    os.waitpid(pid, 0)\nprint('parent' if pid else 'child')")
    assert (r.rc, r.out) == (0, "parent\n"), r


def test_oversized_result_is_killed(ex):
    r = ex.run("print('x' * (17 * 1024 * 1024))")
    assert r.rc == "killed" and r.exc.startswith("OutputLimitError"), r
