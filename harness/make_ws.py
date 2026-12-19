"""Create one agent workspace and print its frozen agent prompt.

Usage: python3 -I harness/make_ws.py BANK_DIR GENOME_ENGINE_DIR WS_ROOT ARM REP BLOCK [TASK_IDS]
ARM is G (Genome) or B (baseline). Block b holds the b-th task of every engine area
(R0b, P0b, K0b, C0b, Q0b, D0b). Task order depends only on (REP, BLOCK), so both arms of a
matched pair see the same order. Writes WS_ROOT/<ARM>-r<REP>-b<BLOCK>/ and prompt.txt inside it.
"""
import hashlib, json, os, random, shutil, sys

HERE = os.path.dirname(os.path.abspath(__file__))
bank_dir, genome_dir, root, arm, rep, block = sys.argv[1:7]
rep, block = int(rep), int(block)
assert arm in ('G', 'B')
ids = sys.argv[7].split(',') if len(sys.argv) > 7 else [f'{a}0{block}' for a in 'RPKCQD']
order = ids[:]
random.Random(int(hashlib.sha256(f'order-{rep}-{block}'.encode()).hexdigest(), 16)).shuffle(order)
ws = os.path.join(root, f'{arm}-r{rep}-b{block}')
assert not os.path.exists(ws), ws
os.makedirs(os.path.join(ws, 'tasks'))
for tid in order:
    shutil.copytree(os.path.join(bank_dir, 'files', tid), os.path.join(ws, 'tasks', tid))
DOCS = ['AGENTS.md', 'API.md', 'README.md', 'REFERENCES.md', 'examples.py', 'regret_matching.py', 'push_sum.py',
        'ramsey.py', 'connectivity.py', 'queue_mm1.py', 'causal.py']
if arm == 'G':
    os.makedirs(os.path.join(ws, 'genome'))
    for f in DOCS:
        src = os.path.join(genome_dir, f)
        if not os.path.exists(src):
            src = os.path.join(genome_dir, '..', '..', f)  # AGENTS.md lives at the repo root
        shutil.copy(src, os.path.join(ws, 'genome', f))
json.dump(dict(arm=arm, rep=rep, block=block, tasks=order, run_budget=6, timeout_s=60, python='/usr/bin/python3.13'),
          open(os.path.join(ws, 'config.json'), 'w'), indent=1)
shutil.copy(os.path.join(HERE, 'lab.py'), os.path.join(ws, 'lab'))
os.chmod(os.path.join(ws, 'lab'), 0o755)
shutil.copy(os.path.join(HERE, 'prelude.py'), os.path.join(ws, '.prelude.py'))
P = os.path.join(HERE, 'prompts')
tools = open(os.path.join(P, f'tools_{arm}.md')).read().strip()
libs = 'standard library plus the DartLab Genome engines' if arm == 'G' else 'standard library only'
prompt = open(os.path.join(P, 'agent_prompt.md')).read().replace('{TOOLS}', tools).replace('{LIBS}', libs) \
    .replace('{N}', str(len(order))).replace('{WS}', ws)
open(os.path.join(ws, 'prompt.txt'), 'w').write(prompt)
print(ws)
