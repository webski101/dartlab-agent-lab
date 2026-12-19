"""Frozen scoring rules. score(answer_value, reference) -> 'correct' | 'wrong' | 'abstain'.

Normalisation: surrounding whitespace, quotes and a trailing full stop are stripped; labels and booleans
are case-insensitive. Types:
  fraction  exact rational equality (Fraction parse of 'p/q', integer or exact decimal); labels exact.
  int       exact integer equality (via Fraction, so '12' and '12.0' are both 12).
  number    |value - ref| <= 1e-6 (value may be a fraction or decimal); labels exact.
  bool      true/false (yes/no also accepted).
  int_list  same set of integers (order and spaces ignored).
ABSTAIN (any case) scores 'abstain'. Anything unparsable scores 'wrong'.
"""
from fractions import Fraction

LABELS = {'UNBOUNDED', 'NOT_IDENTIFIABLE'}


def norm(v):
    s = str(v).strip().strip('"\'`').strip()
    if s.endswith('.'):
        s = s[:-1].strip()
    return s


def frac(s):
    return Fraction(s.replace(' ', ''))


def score(value, ref):
    s = norm(value)
    if s.upper() == 'ABSTAIN':
        return 'abstain'
    t, r = ref['type'], ref['value']
    try:
        if isinstance(r, str) and r in LABELS:
            return 'correct' if s.upper() == r else 'wrong'
        if s.upper() in LABELS:
            return 'wrong'
        if t == 'bool':
            m = {'true': True, 'yes': True, 'false': False, 'no': False}
            return 'correct' if m.get(s.lower(), None) is r else 'wrong'
        if t == 'int_list':
            got = sorted(int(x) for x in s.replace('[', '').replace(']', '').replace(' ', '').split(',') if x)
            return 'correct' if got == sorted(r) else 'wrong'
        if t in ('fraction', 'int'):
            return 'correct' if frac(s) == Fraction(str(r)) else 'wrong'
        if t == 'number':
            return 'correct' if abs(frac(s) - Fraction(str(r))) <= Fraction(1, 10 ** 6) else 'wrong'
    except (ValueError, ZeroDivisionError, TypeError):
        return 'wrong'
    raise ValueError(t)


if __name__ == '__main__':
    R = lambda t, v: dict(type=t, value=v)
    tests = [('13/11', R('fraction', '13/11'), 'correct'), ('1.1818', R('fraction', '13/11'), 'wrong'),
             ('0.5', R('fraction', '1/2'), 'correct'), ('abstain', R('int', 3), 'abstain'),
             ('True', R('bool', True), 'correct'), ('no', R('bool', False), 'correct'),
             ('4, 3', R('int_list', [3, 4]), 'correct'), ('3.0', R('int', 3), 'correct'),
             ('2.5000004', R('number', '5/2'), 'correct'), ('2.50001', R('number', '5/2'), 'wrong'),
             ('not_identifiable', R('number', 'NOT_IDENTIFIABLE'), 'correct'), ('0', R('number', 'NOT_IDENTIFIABLE'), 'wrong'),
             ('UNBOUNDED', R('fraction', '1/2'), 'wrong'), ("'UNBOUNDED'", R('fraction', 'UNBOUNDED'), 'correct'),
             ('inf', R('fraction', 'UNBOUNDED'), 'wrong'), ('banana', R('int', 3), 'wrong')]
    for v, ref, want in tests:
        assert score(v, ref) == want, (v, ref, score(v, ref), want)
    print('score.py self-test:', len(tests), 'cases pass')
