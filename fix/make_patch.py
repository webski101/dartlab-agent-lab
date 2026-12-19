"""Build a patched copy of the six engines that removes blockers B1, B3 and B5 (proposal only).

Usage: python3 -I fix/make_patch.py ORIGINAL_ENGINE_DIR PATCHED_DIR PATCH_FILE
  B1 connectivity.graph accepts edges given as tuples (as csv/str.split parsing produces).
  B3 push_sum / regret_matching name the constraint that failed (length vs magnitude).
  B5 every engine rejects keys it does not read, instead of silently ignoring them.
All other behaviour is unchanged; fix/verify reruns the study's agent code against the patch.
"""
import difflib, os, shutil, sys

src, dst, patch = sys.argv[1:4]
os.makedirs(dst, exist_ok=True)
FILES = ['regret_matching.py', 'push_sum.py', 'ramsey.py', 'connectivity.py', 'queue_mm1.py', 'causal.py']
KEYS = {
    'regret_matching.py': "{'payoffs','steps'}", 'push_sum.py': "{'initial','edges','steps'}", 'ramsey.py': "{'nodes'}",
    'connectivity.py': "{'nodes','edges','removed'}"}
VEC_OLD = ("    if type(xs) is not list or not xs or len(xs)>128 or any(type(x) not in (float,int) or abs(x)>1e9 or not isfinite(x) for x in xs):\n"
           "        raise ValueError('Expected a finite numeric vector with magnitude at most 1e9')\n")
VEC_NEW = ("    if type(xs) is not list or not xs or len(xs)>128:\n"
           "        raise ValueError(f'Expected a list of 1 to 128 numbers, got {len(xs) if type(xs) is list else type(xs).__name__}')\n"
           "    if any(type(x) not in (float,int) or abs(x)>1e9 or not isfinite(x) for x in xs):\n"
           "        raise ValueError('Expected finite numbers with magnitude at most 1e9')\n")
diff = []
for f in FILES:
    old = open(os.path.join(src, f)).read()
    new = old
    if f in KEYS:
        line = "    if type(d) is not dict: raise ValueError('Expected mapping')\n"
        assert line in new, f
        new = new.replace(line, line + f"    if set(d)-{KEYS[f]}: raise ValueError('Unknown keys: '+', '.join(sorted(map(str,set(d)-{KEYS[f]}))))\n", 1)
    if f in ('regret_matching.py', 'push_sum.py'):
        assert VEC_OLD in new, f
        new = new.replace(VEC_OLD, VEC_NEW)
    if f == 'connectivity.py':
        new = new.replace("any(type(e) is not list or len(e)!=2", "any(type(e) not in (list,tuple) or len(e)!=2")
    if f == 'queue_mm1.py':
        line = "def queue(d):\n"
        new = new.replace(line, line + "    if type(d) is dict and set(d)-{'arrival_rate','service_rate'}: raise ValueError('Unknown keys: '+', '.join(sorted(map(str,set(d)-{'arrival_rate','service_rate'}))))\n")
    if f == 'causal.py':
        line = "def validate_protocol(p):\n    if type(p) is not dict: raise ValueError('Protocol must be a mapping')\n"
        allowed = ("{'treatment','outcome','estimand','selection','confounders','mediators','colliders','adjust','observed','edges',"
                   "'consistency','exchangeability','measurement','temporal_order','no_interference','positivity'}")
        assert line in new
        new = new.replace(line, line + f"    if set(p)-{allowed}: raise ValueError('Unknown protocol keys: '+', '.join(sorted(map(str,set(p)-{allowed}))))\n")
    assert new != old, f
    open(os.path.join(dst, f), 'w').write(new)
    diff += difflib.unified_diff(old.splitlines(True), new.splitlines(True), f'a/engines/six-engine-preview/{f}', f'b/engines/six-engine-preview/{f}')
for f in ('examples.py',):
    shutil.copy(os.path.join(src, f), os.path.join(dst, f))
open(patch, 'w').write(''.join(diff))
print(f'patched {len(FILES)} files; patch has {sum(1 for l in diff if l.startswith("+") and not l.startswith("+++"))} added lines')
