"""Run tool-record Python bodies: warm zygotes in a sandbox, one forked child per program.

Spec 02 §5.2 fixes the environment: no prelude (STYLE.md §4.2: every body
imports what it uses), `PYTHONHASHSEED=0` (the `hashseed` argument; lint L98
runs every body a second time under another seed and requires the same
stdout, STYLE L98, Spec 03 §3.5), no network, a private working
directory, 10 s per body, 2 GiB address space, stdout captured, and on an
exception only its last line `Type: message`. The RL stack will run
MODEL-WRITTEN programs through this module, so it is a security boundary
(REVIEW-2 M-6).

Why a zygote. A fresh interpreter that imports sympy costs 0.3-0.6 s, which is
most of the cost of a body. A zygote is a spawned `sys.executable` (never a
fork of the caller, so it inherits no CUDA context: Spec §5.2's reason) that
imports math, fractions, itertools, random, sympy (and numpy when installed)
once, then forks one child per program. The child runs the body in a fresh
`__main__` namespace with only the builtins, so a body that omits an import
still raises `NameError`; its module state changes die with it.

Sandbox (mode "bwrap", the normal mode). Each zygote runs under bubblewrap with
`--unshare-all --unshare-user --disable-userns --die-with-parent --new-session
--clearenv`: new user, mount, pid, net, ipc, uts and cgroup namespaces, no
capabilities. The mount view is: /usr read-only (plus the /bin, /lib, /lib64,
/sbin links), the interpreter prefix and the venv read-only, a private /proc, a
private read-only /dev, a read-only /, and a private tmpfs /tmp (64 MiB) that
is also the working directory and HOME and the only writable place. Nothing else of the host exists: no /etc, no /home except the read-only
interpreter path, no repository. The zygote records the namespaces it really
got (it compares /proc/self/ns/* with the caller's), and they go into the
environment digest.

Fallback (mode "unshare"). When bwrap is missing or cannot start, each zygote
runs under `unshare -rn`: only the user and network namespaces are new. The
host filesystem, pids and ipc are visible. `digest_fields["missing_isolation"]`
names what is missing; it is never silent. With neither tool the constructor
raises ExecutorError.

Per program, the child:
- becomes a new session and process group (`setsid`);
- has only fds 0-2 (/dev/null) and fd 3 (its result pipe); every other fd is
  closed;
- runs with RLIMIT_AS 2 GiB, RLIMIT_CPU timeout+1 s, RLIMIT_NPROC 8,
  RLIMIT_FSIZE 16 MiB, RLIMIT_NOFILE 64, RLIMIT_CORE 0; the zygote is not
  dumpable, so a body cannot ptrace it or open its /proc fds;
- seeds `random` and `numpy.random` with RANDOM_SEED, so a body prints the
  same values on every run.
After the child ends (or at the timeout), the zygote SIGKILLs the child's
process group, then every other process: `kill(-1)` inside its pid namespace
in bwrap mode, a /proc scan for its children in unshare mode. The zygote is a
child subreaper, so a double-forked or `setsid` process still reparents to it
and is killed. Then it empties the working directory. No process and no file
of one program survives into the next.

Results. `rc` is an int exit code, "timeout", "killed" (the child ended without
a well-formed result, or its result passed RESULT_BYTES), or "executor_died"
(the zygote died or stopped answering during this program; the executor
starts a new zygote and continues). Only a sandbox that cannot START raises
ExecutorError.
"""
from __future__ import annotations

import hashlib
import json
import os
import queue
import select
import shutil
import struct
import subprocess
import sys
import tempfile
import threading
import time
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass
from olympiad_data.utils.paths import recorded_executable

TIMEOUT_S = 10.0
MEMORY_BYTES = 2 * 1024 ** 3
PRELOAD = ("math", "fractions", "itertools", "random", "sympy")
OPTIONAL_PRELOAD = ("numpy",)  # preloaded and seeded when installed; the digest says which
RANDOM_SEED = 0
HASHSEED = 0  # PYTHONHASHSEED of every zygote unless the caller asks for another (L98's second run)
RLIMITS = {  # applied in each child; RLIMIT_AS and RLIMIT_CPU come from MEMORY_BYTES and the timeout
    "RLIMIT_NPROC": 8,
    "RLIMIT_FSIZE": 16 * 1024 ** 2,
    "RLIMIT_NOFILE": 64,
    "RLIMIT_CORE": 0,
}
RESULT_BYTES = 16 * 1024 ** 2  # a child's JSON result larger than this is rc "killed"
TMPFS_BYTES = 64 * 1024 ** 2  # bwrap mode: size of the private /tmp
CLEANUP_S = 5.0  # zygote: the longest it tries to kill a program's leftover processes
START_S = 120.0  # parent: the longest a zygote may take to import its modules
GRACE_S = CLEANUP_S + 5.0  # parent: slack past the body timeout before a zygote counts as stopped
NAMESPACES = ("cgroup", "ipc", "mnt", "net", "pid", "user", "uts")

_ZYGOTE = r'''
import builtins, ctypes, errno, io, json, os, resource, select, signal, struct, sys, time
CFG = json.loads(sys.argv[1])
seeded = []
for _m in CFG["preload"]:
    __import__(_m)
for _m in CFG["optional"]:
    try:
        __import__(_m)
    except ModuleNotFoundError:
        continue
    seeded.append(_m)
import random
seeded.insert(0, "random")
if len(os.listdir("/proc/self/task")) != 1:
    raise SystemExit("zygote is multithreaded after preload; fork would be unsafe")

libc = ctypes.CDLL(None, use_errno=True)
for opt, val in ((36, 1), (4, 0)):  # PR_SET_CHILD_SUBREAPER=1, PR_SET_DUMPABLE=0
    if libc.prctl(opt, val, 0, 0, 0) != 0:
        raise OSError(ctypes.get_errno(), f"prctl({opt}, {val}) failed")

MEM, SEED, WORK, PIDNS = CFG["memory"], CFG["seed"], CFG["work"], CFG["pidns"]
import sympy.core.random, sympy.core.symbol


def seed_cheap():
    """Seed the generators a body reaches through `random` and sympy. Cheap,
    so each child repeats it."""
    random.seed(SEED)
    sympy.core.random.seed(SEED)  # sympy's own rng and its assumptions-shuffle rng


# Seeded once, here, before any fork: every child starts from this state and
# the zygote itself never draws from it. numpy's seed costs about 7 ms, too
# much to repeat per child. sympy fixes its Dummy index base from os.urandom at
# import; pin it so Dummy sort keys do not change from one zygote to the next.
seed_cheap()
if "numpy" in seeded:
    sys.modules["numpy"].random.seed(SEED)
sympy.core.symbol.Dummy._prng.seed(SEED)
sympy.core.symbol.Dummy._base_dummy_index = sympy.core.symbol.Dummy._prng.randint(10**6, 9 * 10**6)
RL = [(getattr(resource, k), v) for k, v in CFG["rlimits"].items()]
RESULT_BYTES, CLEANUP_S = CFG["result_bytes"], CFG["cleanup_s"]
inp, outp = sys.stdin.buffer, sys.stdout.buffer
ME = os.getpid()


def read_msg():
    hdr = inp.read(4)
    if len(hdr) < 4:
        return None
    n = struct.unpack(">I", hdr)[0]
    return json.loads(inp.read(n))


def write_msg(obj):
    data = json.dumps(obj).encode()
    outp.write(struct.pack(">I", len(data)) + data)
    outp.flush()


def pidfd_open(pid):
    """os.pidfd_open, which this interpreter build may lack; 434 is the
    pidfd_open syscall number on every Linux architecture that has it."""
    if hasattr(os, "pidfd_open"):
        return os.pidfd_open(pid)
    fd = libc.syscall(434, pid, 0)
    if fd < 0:
        raise OSError(ctypes.get_errno(), "pidfd_open failed")
    return fd


def close_from(lo):
    """Close every fd >= lo. os.closerange loops over the whole soft NOFILE
    limit (about 25 ms at 524288) when the build lacks close_range, so call
    the close_range syscall (436) and list /proc/self/fd only without it."""
    if libc.syscall(436, ctypes.c_uint(lo), ctypes.c_uint(0xFFFFFFFF), ctypes.c_uint(0)) == 0:
        return
    for fd in sorted(int(f) for f in os.listdir("/proc/self/fd")):
        if fd >= lo:
            try:
                os.close(fd)
            except OSError as e:
                if e.errno != errno.EBADF:  # EBADF: the fd listdir itself used, already closed
                    raise


def run_child(body, timeout, w):
    """In the forked child. Never returns: every path ends in os._exit."""
    os.setsid()
    null = os.open(os.devnull, os.O_RDWR)
    for fd in (0, 1, 2):
        os.dup2(null, fd)
    if w != 3:
        os.dup2(w, 3, inheritable=False)
    close_from(4)
    os.chdir(WORK)
    resource.setrlimit(resource.RLIMIT_AS, (MEM, MEM))
    cpu = int(timeout) + 1
    resource.setrlimit(resource.RLIMIT_CPU, (cpu, cpu + 1))
    for lim, val in RL:
        resource.setrlimit(lim, (val, val))
    seed_cheap()
    me = os.getpid()
    so, se = io.StringIO(), io.StringIO()
    sys.stdout, sys.stderr = so, se
    rc, exc = 0, ""
    try:
        exec(compile(body, "<body>", "exec"), {"__name__": "__main__", "__builtins__": builtins})
    except SystemExit as e:
        rc = e.code if isinstance(e.code, int) else 1
    except BaseException as e:
        rc, exc = 1, f"{type(e).__name__}: {e}"
    if os.getpid() != me:  # a process the body forked finished the body too: it has no result to give
        os._exit(0)
    data = json.dumps({"rc": rc, "out": so.getvalue(), "err": se.getvalue(), "exc": exc}).encode()
    view = memoryview(struct.pack(">I", len(data)) + data)
    while view:
        view = view[os.write(3, view):]
    os._exit(0)


def kill_rest():
    """SIGKILL every process a program left behind."""
    if PIDNS:
        try:
            os.kill(-1, signal.SIGKILL)  # every process in this pid namespace except init and the zygote
        except ProcessLookupError:
            pass  # nothing else exists to signal
        return
    for d in os.listdir("/proc"):
        if not d.isdigit():
            continue
        try:
            with open(f"/proc/{d}/stat") as f:
                ppid = int(f.read().rsplit(")", 1)[1].split()[1])
        except (FileNotFoundError, ProcessLookupError):
            continue  # the process ended while we scanned
        if ppid == ME:
            try:
                os.kill(int(d), signal.SIGKILL)
            except ProcessLookupError:
                pass  # it ended after the scan read it


def reap_all():
    """Kill and reap every descendant. The zygote is a subreaper, so each
    orphan is its child, and ECHILD means no descendant is left."""
    deadline = time.monotonic() + CLEANUP_S
    while True:
        try:
            pid, _ = os.waitpid(-1, os.WNOHANG)
        except ChildProcessError:
            return
        if pid:
            continue
        if time.monotonic() > deadline:
            raise RuntimeError("leftover processes survived SIGKILL for %g s" % CLEANUP_S)
        kill_rest()
        time.sleep(0.001)


def wipe(path):
    for e in os.scandir(path):
        if e.is_dir(follow_symlinks=False):
            os.chmod(e.path, 0o700)
            wipe(e.path)
            os.rmdir(e.path)
        else:
            os.unlink(e.path)


def run_one(req):
    timeout = float(req["timeout"])
    r, w = os.pipe()
    pid = os.fork()
    if pid == 0:
        try:
            os.close(r)
            run_child(req["body"], timeout, w)
        finally:
            os._exit(1)
    os.close(w)
    pidfd = pidfd_open(pid)
    os.set_blocking(r, False)
    buf, status, watch = bytearray(), None, [r, pidfd]
    deadline = time.monotonic() + timeout
    while status is None:
        left = deadline - time.monotonic()
        if left <= 0:
            status = "timeout"
            break
        ready, _, _ = select.select(watch, [], [], left)
        if not ready:
            status = "timeout"
            break
        if r in ready or pidfd in ready:  # drain the pipe first, also after the child exits
            while True:
                try:
                    chunk = os.read(r, 1 << 16)
                except BlockingIOError:
                    break
                if not chunk:
                    watch = [x for x in watch if x != r]
                    break
                buf += chunk
                if len(buf) > RESULT_BYTES + 4:
                    status = "overflow"
                    break
        if status is None and pidfd in ready:
            status = "exited"
    try:
        os.killpg(pid, signal.SIGKILL)
    except ProcessLookupError:
        pass  # the group is already empty
    _, wstatus = os.waitpid(pid, 0)
    os.close(pidfd)
    os.close(r)
    reap_all()
    wipe(WORK)
    if status == "timeout":
        return {"rc": "timeout", "out": "", "err": "", "exc": f"TimeoutError: body exceeded {timeout:g} s"}
    if status == "overflow":
        return {"rc": "killed", "out": "", "err": "", "exc": f"OutputLimitError: result exceeded {RESULT_BYTES} bytes"}
    sig = os.WTERMSIG(wstatus) if os.WIFSIGNALED(wstatus) else None
    n = struct.unpack(">I", bytes(buf[:4]))[0] if len(buf) >= 4 else -1
    if n < 0 or len(buf) < 4 + n:
        return {"rc": "killed", "out": "", "err": "",
                "exc": f"KilledError: child ended without a result (signal {sig})"}
    try:
        res = json.loads(bytes(buf[4:4 + n]))
    except ValueError:
        res = None
    if not (isinstance(res, dict) and isinstance(res.get("rc"), int) and not isinstance(res.get("rc"), bool)
            and all(isinstance(res.get(k), str) for k in ("out", "err", "exc"))):
        return {"rc": "killed", "out": "", "err": "", "exc": "KilledError: child wrote a malformed result"}
    return {k: res[k] for k in ("rc", "out", "err", "exc")}


host_ns = CFG["host_ns"]
ns = {k: os.readlink(f"/proc/self/ns/{k}") for k in host_ns}
write_msg({"ready": True, "version": sys.version, "seeded": seeded,
           "unshared": sorted(k for k in host_ns if ns[k] != host_ns[k])})
while True:
    req = read_msg()
    if req is None:
        break
    write_msg(run_one(req))
'''


@dataclass(frozen=True)
class RunResult:
    rc: object  # int exit code, "timeout", "killed", or "executor_died"
    out: str
    err: str
    exc: str  # the last exception line, `Type: message`, or ""

    @property
    def ok(self) -> bool:
        return self.rc == 0 and not self.err


class ExecutorError(Exception):
    """The sandbox could not start (no isolation tool, or a zygote failed to start)."""


class _ZygoteDied(Exception):
    """A running zygote died or stopped answering. Local to one program."""


def _host_namespaces() -> dict:
    return {k: os.readlink(f"/proc/self/ns/{k}") for k in NAMESPACES}


def _ro_roots() -> list:
    """The host directories the interpreter needs, read-only, outside /usr."""
    import importlib.util

    paths = {sys.prefix, sys.base_prefix, sys.exec_prefix, sys.base_exec_prefix,
             os.path.dirname(sys.executable), os.path.dirname(os.path.realpath(sys.executable))}
    for m in PRELOAD + OPTIONAL_PRELOAD:
        spec = importlib.util.find_spec(m)
        if spec is not None and spec.origin not in (None, "built-in", "frozen"):
            paths.add(os.path.dirname(spec.origin))
    paths |= {os.path.realpath(p) for p in paths}
    roots = []
    for p in sorted(paths, key=len):
        if p.startswith("/usr/") or p == "/usr" or any(p == r or p.startswith(r + "/") for r in roots):
            continue
        roots.append(p)
    return roots


def _bwrap_prefix() -> list:
    cmd = ["bwrap", "--unshare-all", "--unshare-user", "--disable-userns", "--die-with-parent",
           "--new-session", "--clearenv", "--hostname", "sandbox", "--ro-bind", "/usr", "/usr"]
    for top in ("/bin", "/lib", "/lib64", "/sbin"):
        if os.path.islink(top):
            cmd += ["--symlink", os.readlink(top), top]
        elif os.path.isdir(top):
            cmd += ["--ro-bind", top, top]
    for root in _ro_roots():
        cmd += ["--ro-bind", root, root]
    cmd += ["--dev", "/dev", "--proc", "/proc", "--size", str(TMPFS_BYTES), "--tmpfs", "/tmp",
            # bwrap builds / and /dev on tmpfs; make both read-only so /tmp is
            # the only writable place, and the zygote wipes it between programs
            "--remount-ro", "/dev", "--remount-ro", "/", "--chdir", "/tmp"]
    return cmd


def sandbox_mode() -> tuple:
    """(mode, missing isolation, reason bwrap was not used). Raises ExecutorError
    when neither bwrap nor `unshare -rn` works on this host."""
    reason = ""
    if shutil.which("bwrap"):
        p = subprocess.run(_bwrap_prefix() + ["/usr/bin/true"], capture_output=True)
        if p.returncode == 0:
            return "bwrap", [], ""
        reason = f"bwrap failed: {p.stderr.decode(errors='replace').strip()[:300]}"
    else:
        reason = "bwrap not installed"
    if shutil.which("unshare"):
        p = subprocess.run(["unshare", "-rn", "true"], capture_output=True)
        if p.returncode == 0:
            return "unshare", ["filesystem", "pid", "ipc", "uts", "cgroup", "mnt"], reason
        reason += f"; unshare -rn failed: {p.stderr.decode(errors='replace').strip()[:300]}"
    raise ExecutorError(f"no sandbox available: {reason}")


class _Zygote:
    def __init__(self, mode: str, root: str, hashseed: int = HASHSEED) -> None:
        self.work = "/tmp" if mode == "bwrap" else tempfile.mkdtemp(prefix="work-", dir=root)
        env = {"PATH": "/usr/bin:/bin", "PYTHONHASHSEED": str(hashseed), "PYTHONDONTWRITEBYTECODE": "1",
               "OMP_NUM_THREADS": "1", "OPENBLAS_NUM_THREADS": "1", "MKL_NUM_THREADS": "1",
               "HOME": self.work, "CUDA_VISIBLE_DEVICES": ""}
        cfg = {"preload": list(PRELOAD), "optional": list(OPTIONAL_PRELOAD), "memory": MEMORY_BYTES,
               "seed": RANDOM_SEED, "work": self.work, "pidns": mode == "bwrap", "rlimits": RLIMITS,
               "result_bytes": RESULT_BYTES, "cleanup_s": CLEANUP_S, "host_ns": _host_namespaces()}
        # `-s -P` instead of `-I`: `-I` implies `-E`, which ignores PYTHONHASHSEED.
        # The environment is scrubbed instead, so no PYTHON* variable leaks in.
        py = [sys.executable, "-s", "-P", "-B", "-c", _ZYGOTE, json.dumps(cfg)]
        if mode == "bwrap":
            prefix = _bwrap_prefix()
            for k, v in env.items():
                prefix += ["--setenv", k, v]
        else:
            prefix = ["unshare", "-rn"]
        self._log = tempfile.TemporaryFile(dir=root)
        self.proc = subprocess.Popen(prefix + py, stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                                     stderr=self._log, cwd=self.work, env=env)
        self._fd = self.proc.stdout.fileno()
        try:
            hello = self._recv(time.monotonic() + START_S)
        except _ZygoteDied as e:
            tail = self.log_tail()  # before kill(), which closes the log
            self.kill()
            raise ExecutorError(f"zygote did not start ({e}): {tail}") from None
        if not hello.get("ready"):
            tail = self.log_tail()
            self.kill()
            raise ExecutorError(f"zygote sent no ready message: {hello!r}: {tail}")
        self.version, self.seeded, self.unshared = hello["version"], hello["seeded"], hello["unshared"]

    def log_tail(self) -> str:
        self._log.seek(0)
        return self._log.read().decode(errors="replace")[-800:]

    def _read_exact(self, n: int, deadline: float) -> bytes:
        buf = bytearray()
        while len(buf) < n:
            left = deadline - time.monotonic()
            if left <= 0:
                raise _ZygoteDied(f"zygote unresponsive for {GRACE_S:g} s past the body timeout")
            ready, _, _ = select.select([self._fd], [], [], left)
            if not ready:
                continue
            chunk = os.read(self._fd, n - len(buf))
            if not chunk:
                raise _ZygoteDied(f"zygote exited (status {self.proc.wait()})")
            buf += chunk
        return bytes(buf)

    def _recv(self, deadline: float) -> dict:
        n = struct.unpack(">I", self._read_exact(4, deadline))[0]
        return json.loads(self._read_exact(n, deadline))

    def _send(self, data: bytes, deadline: float) -> None:
        fd, view = self.proc.stdin.fileno(), memoryview(data)
        while view:
            left = deadline - time.monotonic()
            if left <= 0:
                raise _ZygoteDied("zygote stopped reading its requests")
            _, ready, _ = select.select([], [fd], [], left)
            if not ready:
                continue
            try:
                view = view[os.write(fd, view[:1 << 16]):]
            except BrokenPipeError:
                raise _ZygoteDied(f"zygote exited (status {self.proc.wait()})") from None

    def run(self, body: str, timeout: float) -> RunResult:
        deadline = time.monotonic() + timeout + GRACE_S
        data = json.dumps({"body": body, "timeout": timeout}).encode()
        self._send(struct.pack(">I", len(data)) + data, deadline)
        res = self._recv(deadline)
        return RunResult(res["rc"], res["out"], res["err"], res["exc"])

    def kill(self) -> None:
        self.proc.kill()
        self.proc.wait(timeout=10)
        self._close_files()

    def close(self) -> None:
        if self.proc.poll() is None:
            self.proc.stdin.close()
            try:
                self.proc.wait(timeout=10)
            except subprocess.TimeoutExpired:
                self.proc.kill()
                self.proc.wait(timeout=10)
        self._close_files()

    def _close_files(self) -> None:
        for f in (self.proc.stdin, self.proc.stdout, self._log):
            if not f.closed:
                f.close()


class PyExecutor:
    """A pool of `workers` sandboxed zygotes. `run` is thread-safe; `run_many`
    keeps every zygote busy. A zygote that dies during a program gives that
    program rc "executor_died" and is replaced; the next program runs on the
    new zygote."""

    def __init__(self, workers: int = 2, timeout: float = TIMEOUT_S, hashseed: int = HASHSEED) -> None:
        # PYTHONHASHSEED accepts 0..4294967295 (or "random", which a sandbox that must be
        # reproducible never uses); a bool is an int in Python and is refused by name
        if isinstance(hashseed, bool) or not isinstance(hashseed, int) or not 0 <= hashseed <= 4294967295:
            raise ValueError(f"hashseed must be an int in 0..4294967295, got {hashseed!r}")
        self.workers = workers
        self.timeout = timeout
        self.hashseed = hashseed
        self.mode, missing, self.fallback_reason = sandbox_mode()
        self._tmp = tempfile.TemporaryDirectory(prefix="toolrec-py-")
        # bwrap --die-with-parent is PR_SET_PDEATHSIG, which fires when the
        # THREAD that spawned the zygote exits, not the process. run_many's pool
        # threads exit after each call, so every zygote is spawned from this one
        # thread, which lives until close().
        self._spawner = ThreadPoolExecutor(1, thread_name_prefix="pyexec-spawn")
        self._idle: queue.Queue = queue.Queue()
        self._lock = threading.Lock()
        self._all = []
        self.respawns = 0
        try:
            for _ in range(workers):
                self._idle.put(self._spawn())
        except BaseException:
            self.close()
            raise
        import sympy

        z = self._all[0]
        if self.mode == "bwrap":
            self.isolation = "bwrap"
            network = "bwrap --unshare-all"
        else:
            self.isolation = "unshare -rn (network and user namespaces only)"
            network = "unshare -rn"
        self.digest_fields = {
            "python": z.version,
            "sympy": sympy.__version__,
            "executable": recorded_executable(sys.executable),
            "preload": ",".join(PRELOAD),
            "seeded_modules": ",".join(z.seeded),
            "random_seed": RANDOM_SEED,
            "isolation": self.mode,
            "missing_isolation": missing,
            "fallback_reason": self.fallback_reason,
            "namespaces": z.unshared,
            "network_isolation": network,
            "hashseed": str(hashseed),
            "timeout_s": timeout,
            "memory_bytes": MEMORY_BYTES,
            "rlimits": RLIMITS,
            "result_bytes": RESULT_BYTES,
            "tmpfs_bytes": TMPFS_BYTES if self.mode == "bwrap" else None,
        }

    def _spawn(self) -> _Zygote:
        z = self._spawner.submit(_Zygote, self.mode, self._tmp.name, self.hashseed).result()
        with self._lock:
            self._all.append(z)
        return z

    @property
    def environment_digest(self) -> str:
        return hashlib.sha256(json.dumps(self.digest_fields, sort_keys=True).encode()).hexdigest()[:16]

    def run(self, body: str) -> RunResult:
        z = self._idle.get()
        try:
            res = z.run(body, self.timeout)
        except _ZygoteDied as e:
            res = RunResult("executor_died", "", "", f"ExecutorDied: {e}")
            z.kill()
            with self._lock:
                self._all.remove(z)
                self.respawns += 1
            z = self._spawn()  # ExecutorError here means the sandbox can no longer start: the job stops
        except BaseException:
            self._idle.put(z)
            raise
        self._idle.put(z)
        return res

    def run_many(self, bodies: list) -> list:
        with ThreadPoolExecutor(self.workers) as pool:
            return list(pool.map(self.run, bodies))

    def close(self) -> None:
        for z in self._all:
            z.close()
        self._spawner.shutdown()
        self._tmp.cleanup()

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        self.close()
