#!/usr/bin/env python3
"""
Non-invasive profiler that attaches to a running training process.

Zero code changes to the training script. Uses /proc + nvidia-smi + py-spy.

Usage:
    # Quick 30s profile (no sudo needed)
    python scripts/profiling/attach_profiler.py

    # Full profile with py-spy stacks (needs ptrace access)
    echo 0 | sudo tee /proc/sys/kernel/yama/ptrace_scope
    python scripts/profiling/attach_profiler.py --duration 120 --pyspy

    # With flamegraph
    python scripts/profiling/attach_profiler.py --duration 60 --flamegraph
"""

import argparse
import json
import os
import subprocess
import sys
import time
from collections import defaultdict
from pathlib import Path


def find_training_pid():
    """Auto-detect the training process PID."""
    try:
        result = subprocess.run(
            ["pgrep", "-f", "train_olympiad"],
            capture_output=True, text=True
        )
        pids = [p for p in result.stdout.strip().split('\n') if p]
        pids = [int(p) for p in pids if int(p) != os.getpid()]
        if pids:
            return pids[0]
    except Exception:
        pass
    return None


def read_proc(pid, filename):
    try:
        return Path(f"/proc/{pid}/{filename}").read_text()
    except Exception:
        return None


def get_thread_info(pid):
    """Snapshot all thread states."""
    threads = []
    task_dir = Path(f"/proc/{pid}/task")
    if not task_dir.exists():
        return threads
    hz = os.sysconf('SC_CLK_TCK')
    for tid_dir in task_dir.iterdir():
        try:
            comm = (tid_dir / "comm").read_text().strip()
            stat = (tid_dir / "stat").read_text().strip()
            wchan = (tid_dir / "wchan").read_text().strip()
            paren_end = stat.rfind(')')
            fields = stat[paren_end + 2:].split()
            utime = int(fields[11])
            stime = int(fields[12])
            threads.append({
                'tid': int(tid_dir.name),
                'comm': comm,
                'state': fields[0],
                'wchan': wchan,
                'cpu_sec': (utime + stime) / hz,
            })
        except Exception:
            continue
    return sorted(threads, key=lambda t: -t['cpu_sec'])


def gpu_sample():
    """Single GPU utilization sample."""
    try:
        r = subprocess.run(
            ["nvidia-smi",
             "--query-gpu=utilization.gpu,utilization.memory,power.draw,"
             "memory.used,memory.total,temperature.gpu,clocks.current.sm",
             "--format=csv,noheader,nounits"],
            capture_output=True, text=True, timeout=5
        )
        if r.returncode == 0:
            p = [x.strip() for x in r.stdout.strip().split(',')]
            return {
                'sm': float(p[0]), 'membw': float(p[1]),
                'power': float(p[2]), 'vram_used': float(p[3]),
                'vram_total': float(p[4]), 'temp': float(p[5]),
                'clock': float(p[6]),
            }
    except Exception:
        pass
    return None


def cpu_snapshot(pid):
    """Get CPU ticks for rate calculation."""
    stat = read_proc(pid, "stat")
    if not stat:
        return None
    paren_end = stat.rfind(')')
    fields = stat[paren_end + 2:].split()
    return int(fields[11]) + int(fields[12])  # utime + stime


def io_snapshot(pid):
    """Get I/O bytes for rate calculation."""
    io = read_proc(pid, "io")
    if not io:
        return None
    result = {}
    for line in io.strip().split('\n'):
        k, v = line.split(':')
        result[k.strip()] = int(v.strip())
    return result


def pyspy_dump(pid):
    """Get Python stack trace via py-spy."""
    try:
        r = subprocess.run(
            ["py-spy", "dump", "--pid", str(pid), "--nonblocking"],
            capture_output=True, text=True, timeout=10
        )
        return r.stdout if r.returncode == 0 else f"[py-spy error: {r.stderr.strip()}]"
    except FileNotFoundError:
        return "[py-spy not installed]"
    except Exception as e:
        return f"[py-spy error: {e}]"


def pyspy_record(pid, duration, output):
    """Record flamegraph."""
    try:
        r = subprocess.run(
            ["py-spy", "record", "--pid", str(pid),
             "--duration", str(duration), "--format", "speedscope",
             "--output", str(output), "--nonblocking"],
            capture_output=True, text=True, timeout=duration + 30
        )
        return r.returncode == 0, r.stderr.strip()
    except Exception as e:
        return False, str(e)


def sample_loop(pid, duration, interval=1.0):
    """Continuous sampling of GPU + CPU + I/O."""
    hz = os.sysconf('SC_CLK_TCK')
    samples = []
    t0 = time.monotonic()
    prev_cpu = cpu_snapshot(pid)
    prev_io = io_snapshot(pid)
    prev_t = t0

    while time.monotonic() - t0 < duration:
        time.sleep(interval)
        now = time.monotonic()
        dt = now - prev_t

        s = {'t': round(now - t0, 2)}

        gpu = gpu_sample()
        if gpu:
            s.update(gpu)

        cpu = cpu_snapshot(pid)
        if cpu is not None and prev_cpu is not None:
            s['cpu_pct'] = round((cpu - prev_cpu) / hz / dt * 100, 1)

        io = io_snapshot(pid)
        if io and prev_io:
            s['io_read_mbs'] = round((io['read_bytes'] - prev_io['read_bytes']) / dt / 1e6, 2)
            s['io_write_mbs'] = round((io['write_bytes'] - prev_io['write_bytes']) / dt / 1e6, 2)

        samples.append(s)
        prev_cpu, prev_io, prev_t = cpu, io, now

        # Live status
        sm = s.get('sm', '?')
        cpup = s.get('cpu_pct', '?')
        pwr = s.get('power', '?')
        vram = s.get('vram_used', '?')
        print(f"\r  [{s['t']:6.1f}s] SM={sm:>3}%  CPU={cpup:>5}%  "
              f"Power={pwr:>3}W  VRAM={vram:>5} MB", end='', flush=True)

    print()
    return samples


def analyze(samples):
    """Detect stalls, compute stats."""
    if not samples:
        return {}

    def stat(vals):
        if not vals:
            return {}
        return {'mean': round(sum(vals)/len(vals), 1),
                'min': round(min(vals), 1),
                'max': round(max(vals), 1)}

    sm_vals = [s['sm'] for s in samples if 'sm' in s]
    cpu_vals = [s['cpu_pct'] for s in samples if 'cpu_pct' in s]
    pwr_vals = [s['power'] for s in samples if 'power' in s]
    vram_vals = [s['vram_used'] for s in samples if 'vram_used' in s]

    # Detect stalls (SM < 50%)
    stalls = []
    in_stall = False
    stall_start = None
    for s in samples:
        if 'sm' not in s:
            continue
        if s['sm'] < 50:
            if not in_stall:
                in_stall, stall_start = True, s['t']
        elif in_stall:
            stalls.append({'start': stall_start, 'end': s['t'],
                           'dur': round(s['t'] - stall_start, 2)})
            in_stall = False
    if in_stall and samples:
        stalls.append({'start': stall_start, 'end': samples[-1]['t'],
                       'dur': round(samples[-1]['t'] - stall_start, 2)})

    total_t = samples[-1]['t'] - samples[0]['t'] if len(samples) > 1 else 1
    stall_t = sum(s['dur'] for s in stalls)

    return {
        'sm': stat(sm_vals),
        'cpu': stat(cpu_vals),
        'power': stat(pwr_vals),
        'vram': {**stat(vram_vals),
                 'swing': round(max(vram_vals) - min(vram_vals), 0) if vram_vals else 0},
        'stalls': stalls,
        'total_sec': round(total_t, 1),
        'stall_sec': round(stall_t, 1),
        'stall_pct': round(stall_t / total_t * 100, 1) if total_t > 0 else 0,
        'effective_sm': round(sum(sm_vals) / len(sm_vals), 1) if sm_vals else 0,
    }


def report(pid, threads, analysis, stacks, args):
    """Print profiling report."""
    print("\n" + "=" * 72)
    print(f"  TRAINING PROFILER — PID {pid}")
    print(f"  Duration: {analysis['total_sec']}s  |  {time.strftime('%Y-%m-%d %H:%M:%S')}")
    print("=" * 72)

    sm = analysis['sm']
    vram = analysis['vram']
    pwr = analysis['power']
    cpu = analysis['cpu']

    print(f"\n  GPU SM:     avg {sm.get('mean',0):5.1f}%   min {sm.get('min',0):5.1f}%   max {sm.get('max',0):5.1f}%")
    print(f"  Power:      avg {pwr.get('mean',0):5.0f}W    min {pwr.get('min',0):5.0f}W    max {pwr.get('max',0):5.0f}W")
    print(f"  VRAM:       avg {vram.get('mean',0):5.0f} MB  swing {vram.get('swing',0):5.0f} MB")
    print(f"  CPU (main): avg {cpu.get('mean',0):5.1f}%   max {cpu.get('max',0):5.1f}%")

    stalls = analysis['stalls']
    stall_pct = analysis['stall_pct']
    print(f"\n  GPU Stalls (SM < 50%): {len(stalls)} events, {analysis['stall_sec']}s total ({stall_pct:.1f}%)")
    for i, st in enumerate(stalls[:10]):
        print(f"    #{i+1}: t={st['start']:.1f}s — {st['end']:.1f}s  ({st['dur']:.1f}s)")

    # Thread summary
    active = [t for t in threads if t['cpu_sec'] > 1.0]
    idle = len(threads) - len(active)
    print(f"\n  Threads: {len(threads)} total, {len(active)} active (>1s CPU), {idle} idle")

    names = defaultdict(int)
    for t in threads:
        names[t['comm']] += 1
    print(f"  Names: {dict(sorted(names.items(), key=lambda x: -x[1]))}")

    if active:
        print(f"\n  Top threads by CPU time:")
        for t in active[:8]:
            print(f"    TID {t['tid']:>8}  {t['comm']:>15}  "
                  f"cpu={t['cpu_sec']:.1f}s  state={t['state']}  wchan={t['wchan']}")

    # py-spy stacks
    if stacks and not stacks.startswith('['):
        print(f"\n  Python Stack Traces:")
        # Parse and show key threads
        current_thread = None
        interesting = False
        shown_lines = 0
        for line in stacks.split('\n'):
            if line.startswith('Thread'):
                current_thread = line
                interesting = any(kw in line.lower() for kw in
                                  ['main', 'active', 'running'])
                if not interesting:
                    # Show any thread that's not just sleeping on a lock
                    interesting = True  # show all, we'll trim
                if interesting:
                    print(f"\n    {line}")
                    shown_lines = 0
            elif interesting and line.strip() and shown_lines < 15:
                print(f"      {line}")
                shown_lines += 1
    elif stacks:
        print(f"\n  py-spy: {stacks}")

    # Diagnosis
    print(f"\n{'='*72}")
    print(f"  DIAGNOSIS")
    print(f"{'='*72}")

    if stall_pct > 3:
        speedup = 100 / (100 - stall_pct)
        print(f"\n  [!] GPU idle {stall_pct:.1f}% of time → {speedup:.2f}x speedup if eliminated")
        if vram.get('swing', 0) > 500:
            print(f"      VRAM swing {vram['swing']:.0f} MB → eval/generation causing stalls")
            print(f"      FIX: async eval on separate CUDA stream, or reduce eval frequency")

    if cpu.get('mean', 0) > 80:
        print(f"\n  [!] Main thread CPU-bound ({cpu['mean']:.0f}%)")
        print(f"      Likely: data collation, tokenization, or Python overhead in training loop")
        print(f"      Use py-spy flamegraph to identify exact bottleneck")

    if idle > 50:
        print(f"\n  [i] {idle} idle threads (likely oversized thread pools)")

    eff = analysis['effective_sm']
    theoretical_max = sm.get('max', 100)
    if theoretical_max > 0:
        efficiency = eff / theoretical_max * 100
        print(f"\n  Effective utilization: {eff:.0f}% (peak {theoretical_max:.0f}%, "
              f"efficiency {efficiency:.0f}%)")

    print()


def main():
    parser = argparse.ArgumentParser(description="Attach profiler to running training")
    parser.add_argument("--pid", type=int, help="Training PID (auto-detected)")
    parser.add_argument("--duration", type=int, default=60, help="Sample duration (seconds)")
    parser.add_argument("--interval", type=float, default=1.0, help="Sample interval (seconds)")
    parser.add_argument("--pyspy", action="store_true", help="Include py-spy stack dump")
    parser.add_argument("--flamegraph", action="store_true", help="Record py-spy flamegraph")
    parser.add_argument("--output", type=str, default="/tmp/attach_profile.json")
    args = parser.parse_args()

    pid = args.pid or find_training_pid()
    if not pid or not Path(f"/proc/{pid}").exists():
        print(f"ERROR: Process {pid or 'not found'} does not exist", file=sys.stderr)
        sys.exit(1)

    cmd = (read_proc(pid, "cmdline") or "").replace('\0', ' ')[:120]
    print(f"Target: PID {pid}")
    print(f"  {cmd}...")
    print(f"Sampling for {args.duration}s...\n")

    # Thread snapshot
    threads = get_thread_info(pid)

    # Continuous sampling
    samples = sample_loop(pid, args.duration, args.interval)

    # py-spy
    stacks = ""
    if args.pyspy or args.flamegraph:
        print("Getting py-spy stack dump...")
        stacks = pyspy_dump(pid)

    if args.flamegraph:
        fg_path = args.output.replace('.json', '.speedscope.json')
        print(f"Recording {args.duration}s flamegraph to {fg_path}...")
        ok, msg = pyspy_record(pid, min(args.duration, 30), fg_path)
        if ok:
            print(f"  Flamegraph saved: {fg_path}")
            print(f"  View: https://www.speedscope.app/ (drag and drop)")
        else:
            print(f"  Flamegraph failed: {msg}")

    # Analyze and report
    analysis = analyze(samples)
    report(pid, threads, analysis, stacks, args)

    # Save raw data
    data = {
        'pid': pid, 'timestamp': time.time(),
        'duration': args.duration, 'threads': threads,
        'samples': samples, 'analysis': analysis,
    }
    with open(args.output, 'w') as f:
        json.dump(data, f, indent=2)
    print(f"Raw data: {args.output}")


if __name__ == "__main__":
    main()
