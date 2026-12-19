"""Re-execute every logged agent code run in a rebuilt workspace and compare stdout byte for byte.

Usage: python3 -I harness/replay.py RUNS_ROOT PYTHON_EXE PROMPTS_DIR ENGINE_DIR OUT_JSON
  RUNS_ROOT    results/runs (config.json + log.jsonl per session)
  PROMPTS_DIR  tasks/prompts (the task files the agents saw)
  ENGINE_DIR   the pinned engine directory; pass a patched copy to test a proposed fix
Each session is rebuilt in a temp directory: its tasks, the harness prelude, and (Genome arm only)
the six engine modules. Runs replay in their original order with PYTHONHASHSEED=0, as in the trials.
"""
import hashlib, json, os, re, shutil, subprocess, sys, tempfile

root, py, prompts, engines, out = sys.argv[1:6]
HERE = os.path.dirname(os.path.abspath(__file__))
def normalise(text):
    """Remove the two sources of run-to-run variation found in the logs: memory addresses in object
    reprs, and the iteration order of printed sets/dict keys of strings (string hashing is randomised:
    the harness set PYTHONHASHSEED=0 but ran python -I, which ignores PYTHON* variables)."""
    text = re.sub(r' at 0x[0-9a-f]+', ' at 0xADDR', text)
    return re.sub(r'\{([^{}]*)\}', lambda m: '{' + ', '.join(sorted(m.group(1).split(', '))) + '}', text)


MODS = ['regret_matching.py', 'push_sum.py', 'ramsey.py', 'connectivity.py', 'queue_mm1.py', 'causal.py']
res = dict(python=subprocess.run([py, '-c', 'import sys;print(sys.version.split()[0])'], capture_output=True, text=True).stdout.strip(),
           engine_dir_sha256=hashlib.sha256(b''.join(open(os.path.join(engines, m), 'rb').read() for m in MODS)).hexdigest(),
           runs=0, identical=0, equivalent_after_normalising=0, logged_failures=0, differing=[])
for ws in sorted(os.listdir(root)):
    src = os.path.join(root, ws)
    if not os.path.exists(os.path.join(src, 'log.jsonl')):
        continue
    cfg = json.load(open(os.path.join(src, 'config.json')))
    runs = [r for r in map(json.loads, open(os.path.join(src, 'log.jsonl'))) if r['kind'] == 'run']
    with tempfile.TemporaryDirectory() as tmp:
        dst = os.path.join(tmp, ws)
        os.makedirs(os.path.join(dst, 'runs'))
        for tid in cfg['tasks']:
            shutil.copytree(os.path.join(prompts, tid), os.path.join(dst, 'tasks', tid))
        if cfg['arm'] == 'G':
            os.makedirs(os.path.join(dst, 'genome'))
            for m in MODS:
                shutil.copy(os.path.join(engines, m), os.path.join(dst, 'genome', m))
        shutil.copy(os.path.join(src, 'config.json'), os.path.join(dst, 'config.json'))
        shutil.copy(os.path.join(HERE, 'prelude.py'), os.path.join(dst, '.prelude.py'))
        for r in runs:
            cp = os.path.join(dst, 'runs', f"{r['task']}_{r['run']}.py")
            open(cp, 'w').write(r['code'])
            env = {'PATH': '/usr/bin:/bin', 'PYTHONHASHSEED': '0', 'LAB_WS': dst, 'LAB_TASK': r['task'], 'LAB_RUN': str(r['run']),
                   'LANG': 'C.UTF-8'}
            res['runs'] += 1
            res['logged_failures'] += r['rc'] != 0
            try:
                p = subprocess.run([py, '-I', os.path.join(dst, '.prelude.py'), cp], cwd=os.path.join(dst, 'tasks', r['task']),
                                   env=env, capture_output=True, text=True, timeout=180)
                h, rc, tail = hashlib.sha256(p.stdout.encode()).hexdigest(), p.returncode, (p.stderr.strip().splitlines() or [''])[-1][:160]
            except subprocess.TimeoutExpired:
                h, rc, tail = 'timeout', 'timeout', ''
            if h == r['stdout_sha256'] and (rc == 0) == (r['rc'] == 0):
                res['identical'] += 1
            elif h != 'timeout' and (rc == 0) == (r['rc'] == 0) and normalise(p.stdout) == normalise(r['stdout']):
                res['equivalent_after_normalising'] += 1
            else:
                res['differing'].append(dict(ws=ws, task=r['task'], run=r['run'], logged_rc=r['rc'], replay_rc=rc,
                                             logged_stdout=r['stdout_sha256'][:12], replay_stdout=h[:12], replay_stderr_tail=tail))
json.dump(res, open(out, 'w'), indent=1, sort_keys=True)
print(f"{res['python']}: {res['identical']}/{res['runs']} runs byte-identical; {res['equivalent_after_normalising']} identical after "
      f"normalising addresses and set order; {len(res['differing'])} differ")
for d in res['differing']:
    print(' ', d)
