"""Runs before every agent code execution (python -I .prelude.py CODE.py).

Arm G: puts ./genome on sys.path and wraps the public engine functions so that every call is
logged (function, success or exception, input keys, keys the engine does not use). The wrapper
returns the engine's own result unchanged.
Arm B: blocks importing the six engine modules (they are also absent from the workspace).
"""
import functools, json, os, runpy, sys, time

WS = os.environ['LAB_WS']
CFG = json.load(open(os.path.join(WS, 'config.json')))
ENGINE_MODULES = ('regret_matching', 'push_sum', 'ramsey', 'connectivity', 'queue_mm1', 'causal')
KNOWN = {
    'regret_matching.regret': {'payoffs', 'steps'},
    'push_sum.push_sum': {'initial', 'edges', 'steps'},
    'ramsey.ramsey': {'nodes'},
    'connectivity.graph': {'nodes', 'edges', 'removed'},
    'queue_mm1.queue': {'arrival_rate', 'service_rate'},
    'causal.estimate': {'treatment', 'outcome', 'estimand', 'selection', 'confounders', 'mediators', 'colliders',
                        'adjust', 'observed', 'edges', 'consistency', 'exchangeability', 'measurement',
                        'temporal_order', 'no_interference', 'positivity'},
}
KNOWN['causal.identify'] = KNOWN['causal.estimate']
_depth = [0]


def _log(rec):
    with open(os.path.join(WS, 'engine_calls.jsonl'), 'a') as f:
        f.write(json.dumps(rec, sort_keys=True, default=str) + '\n')


def _wrap(name, fn):
    @functools.wraps(fn)
    def inner(*args, **kw):
        outer = _depth[0] == 0
        _depth[0] += 1
        d = args[0] if args else None
        keys = sorted(d.keys()) if isinstance(d, dict) else None
        rec = dict(task=os.environ['LAB_TASK'], run=int(os.environ['LAB_RUN']), func=name, t=time.time(),
                   input_keys=keys, unknown_keys=sorted(set(keys) - KNOWN[name]) if keys is not None else None)
        try:
            out = fn(*args, **kw)
            if outer:
                rec.update(ok=True, status=out.get('status') if isinstance(out, dict) else None)
                _log(rec)
            return out
        except BaseException as e:
            if outer:
                rec.update(ok=False, error=f'{type(e).__name__}: {e}'[:300])
                _log(rec)
            raise
        finally:
            _depth[0] -= 1
    return inner


if CFG['arm'] == 'G':
    gdir = os.path.join(WS, 'genome')
    sys.path.insert(0, gdir)
    import importlib
    for mod in ENGINE_MODULES:
        m = importlib.import_module(mod)
        for qual in KNOWN:
            mname, fname = qual.split('.')
            if mname == mod:
                setattr(m, fname, _wrap(qual, getattr(m, fname)))
else:
    class _Block:
        def find_spec(self, name, path=None, target=None):
            if name.split('.')[0] in ENGINE_MODULES:
                raise ModuleNotFoundError(f'No module named {name!r}')
            return None
    sys.meta_path.insert(0, _Block())

code = sys.argv[1]
sys.argv = [code]
sys.path.insert(0, os.getcwd())
runpy.run_path(code, run_name='__main__')
