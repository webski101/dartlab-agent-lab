#!/usr/bin/env -S python3.13 -I
"""The agents' only execution interface ('lab'). One copy per workspace; reads ./config.json.

  lab tasks                       list the workspace's tasks in order, with run counts and status
  lab show ID                     print the task prompt and list its files
  lab run ID [< code]             execute Python code from stdin (budget: RUN_BUDGET runs per task)
  lab answer ID VALUE --confidence N [--note TEXT]

Every run is logged (code, stdout, stderr, exit code, wall time) to log.jsonl; answers to answers.jsonl.
"""
import hashlib, json, os, subprocess, sys, time

WS = os.path.dirname(os.path.abspath(__file__))
CFG = json.load(open(os.path.join(WS, 'config.json')))
RUN_BUDGET, TIMEOUT, SHOW = CFG['run_budget'], CFG['timeout_s'], 6000
PY = CFG['python']


def jl(name):
    p = os.path.join(WS, name)
    return [json.loads(l) for l in open(p)] if os.path.exists(p) else []


def append(name, rec):
    with open(os.path.join(WS, name), 'a') as f:
        f.write(json.dumps(rec, sort_keys=True) + '\n')


def status(tid):
    runs = [r for r in jl('log.jsonl') if r['task'] == tid and r['kind'] == 'run']
    ans = [a for a in jl('answers.jsonl') if a['task'] == tid]
    return len(runs), (ans[0] if ans else None)


def need_task(tid):
    if tid not in CFG['tasks']:
        sys.exit(f'lab: unknown task {tid!r}; your tasks are {", ".join(CFG["tasks"])}')


def clip(s):
    return s if len(s) <= SHOW else s[:SHOW] + f'\n... [{len(s) - SHOW} more characters not shown]'


def main(argv):
    if not argv:
        sys.exit(__doc__)
    cmd = argv[0]
    if cmd == 'tasks':
        for tid in CFG['tasks']:
            n, a = status(tid)
            print(f'{tid}  runs used {n}/{RUN_BUDGET}  ' + ('ANSWERED' if a else 'open'))
        return
    if len(argv) < 2:
        sys.exit(__doc__)
    tid = argv[1]
    need_task(tid)
    tdir = os.path.join(WS, 'tasks', tid)
    if cmd == 'show':
        append('log.jsonl', dict(kind='show', task=tid, t=time.time()))
        print(open(os.path.join(tdir, 'prompt.md')).read())
        print('Files in', tdir + ':', ', '.join(sorted(os.listdir(tdir))))
        return
    if cmd == 'run':
        n, a = status(tid)
        if a:
            sys.exit(f'lab: {tid} is already answered; no more runs.')
        if n >= RUN_BUDGET:
            sys.exit(f'lab: run budget for {tid} exhausted ({RUN_BUDGET}/{RUN_BUDGET}). Submit an answer.')
        code = sys.stdin.read()
        k = n + 1
        os.makedirs(os.path.join(WS, 'runs'), exist_ok=True)
        cpath = os.path.join(WS, 'runs', f'{tid}_{k}.py')
        with open(cpath, 'w') as f:
            f.write(code)
        env = {'PATH': '/usr/bin:/bin', 'PYTHONHASHSEED': '0', 'LAB_WS': WS, 'LAB_TASK': tid, 'LAB_RUN': str(k),
               'LANG': 'C.UTF-8'}
        t0 = time.time()
        try:
            p = subprocess.run([PY, '-I', os.path.join(WS, '.prelude.py'), cpath], cwd=tdir, env=env,
                               capture_output=True, text=True, timeout=TIMEOUT)
            out, err, rc = p.stdout, p.stderr, p.returncode
        except subprocess.TimeoutExpired as e:
            out = (e.stdout or b'').decode() if isinstance(e.stdout, bytes) else (e.stdout or '')
            err = f'TIMEOUT after {TIMEOUT}s'
            rc = 'timeout'
        dt = round(time.time() - t0, 3)
        append('log.jsonl', dict(kind='run', task=tid, run=k, t=t0, wall_s=dt, rc=rc, code=code,
                                 stdout=out, stderr=err, code_sha256=hashlib.sha256(code.encode()).hexdigest(),
                                 stdout_sha256=hashlib.sha256(out.encode()).hexdigest()))
        print(clip(out), end='' if out.endswith('\n') or not out else '\n')
        if err:
            print('--- stderr ---\n' + clip(err))
        print(f'--- exit {rc}, {dt}s, run {k}/{RUN_BUDGET} for {tid} ---')
        return
    if cmd == 'answer':
        if len(argv) < 3 or '--confidence' not in argv:
            sys.exit("usage: lab answer ID 'VALUE' --confidence N [--note TEXT]")
        n, a = status(tid)
        if a:
            sys.exit(f'lab: {tid} already answered ({a["value"]!r}); answers are final.')
        value = argv[2]
        i = argv.index('--confidence')
        try:
            conf = float(argv[i + 1])
            assert 0 <= conf <= 100
        except Exception:
            sys.exit('lab: confidence must be a number from 0 to 100')
        note = argv[argv.index('--note') + 1] if '--note' in argv else ''
        append('answers.jsonl', dict(task=tid, value=value, confidence=conf, note=note, runs_used=n, t=time.time()))
        print(f'Recorded {tid}: {value!r} (confidence {conf:g}).')
        return
    sys.exit(__doc__)


if __name__ == '__main__':
    main(sys.argv[1:])
