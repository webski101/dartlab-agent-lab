"""Re-execute every logged agent code run in a fresh copy of its workspace and compare stdout.

Usage: python3 -I harness/replay.py RUNS_ROOT PYTHON_EXE OUT_JSON
For each workspace, copies tasks/, genome/, config.json and .prelude.py to a temp dir, then replays the
runs in their original order with the same interpreter flags and PYTHONHASHSEED=0, comparing the
SHA-256 of stdout with the logged value. Engine-call logging goes to the temp copy, not the original.
"""
import hashlib, json, os, shutil, subprocess, sys, tempfile

root, py, out = sys.argv[1:4]
res = dict(python=subprocess.run([py, '-c', 'import sys;print(sys.version.split()[0])'], capture_output=True, text=True).stdout.strip(),
           runs=0, identical=0, differing=[], timeouts=0)
for ws in sorted(os.listdir(root)):
    src = os.path.join(root, ws)
    if not os.path.exists(os.path.join(src, 'log.jsonl')):
        continue
    runs = [r for r in map(json.loads, open(os.path.join(src, 'log.jsonl'))) if r['kind'] == 'run']
    with tempfile.TemporaryDirectory() as tmp:
        dst = os.path.join(tmp, ws)
        os.makedirs(dst)
        for name in ('tasks', 'genome'):
            if os.path.isdir(os.path.join(src, name)):
                shutil.copytree(os.path.join(src, name), os.path.join(dst, name))
        for name in ('config.json', '.prelude.py'):
            shutil.copy(os.path.join(src, name), os.path.join(dst, name))
        os.makedirs(os.path.join(dst, 'runs'))
        for r in runs:
            cp = os.path.join(dst, 'runs', f"{r['task']}_{r['run']}.py")
            open(cp, 'w').write(r['code'])
            env = {'PATH': '/usr/bin:/bin', 'PYTHONHASHSEED': '0', 'LAB_WS': dst, 'LAB_TASK': r['task'],
                   'LAB_RUN': str(r['run']), 'LANG': 'C.UTF-8'}
            res['runs'] += 1
            try:
                p = subprocess.run([py, '-I', os.path.join(dst, '.prelude.py'), cp], cwd=os.path.join(dst, 'tasks', r['task']),
                                   env=env, capture_output=True, text=True, timeout=120)
                h = hashlib.sha256(p.stdout.encode()).hexdigest()
            except subprocess.TimeoutExpired:
                res['timeouts'] += 1
                h = 'timeout'
            if h == r['stdout_sha256']:
                res['identical'] += 1
            else:
                res['differing'].append(dict(ws=ws, task=r['task'], run=r['run'], logged_rc=r['rc'], logged=r['stdout_sha256'][:12], replay=h[:12]))
json.dump(res, open(out, 'w'), indent=1, sort_keys=True)
print(f"{res['python']}: {res['identical']}/{res['runs']} runs reproduce stdout byte-for-byte; {len(res['differing'])} differ; {res['timeouts']} timeouts")
