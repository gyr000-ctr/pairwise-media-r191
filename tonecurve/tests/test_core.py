import math

import pytest

import tonecurve

def _raises(fn):
    try:
        fn()
    except Exception:
        return True
    return False


def _under(fn, limit):
    import time
    t0 = time.perf_counter()
    fn()
    return (time.perf_counter() - t0) <= limit


PTS = [(0.0, 0.0), (0.25, 0.1), (0.5, 0.4), (0.75, 0.8), (1.0, 1.0)]


def _t():
    return tonecurve.ToneCurve(PTS)

CASES = [
    ('eval_float', lambda: isinstance(_t().eval(0.3), float)),
    ('knot_exact_start', lambda: abs(_t().eval(0.0)) < 1e-12),
    ('knot_exact_end', lambda: abs(_t().eval(1.0) - 1.0) < 1e-12),
    ('knot_exact_mid', lambda: abs(_t().eval(0.5) - 0.4) < 1e-12),
    ('monotone_true', lambda: _t().monotone() is True),
    ('monotone_values', lambda: (_t().eval(0.2) <= _t().eval(0.4))[0]),
    ('knots_count', lambda: _t().knots() == 5),
    ('slopes_len', lambda: len(_t().slopes()) == 4),
    ('slopes_nonneg', lambda: all(s >= 0.0 for s in _t().slopes())),
    ('clamp_low', lambda: abs(_t().eval(-1.0)) < 1e-12),
    ('clamp_high', lambda: abs(_t().eval(2.0) - 1.0) < 1e-12),
    ('bad_empty', lambda: (_t().knots(), _raises(lambda: tonecurve.ToneCurve([])))[1]),
    ('bad_x_order', lambda: (_t().knots(), _raises(lambda: tonecurve.ToneCurve([(0.5, 0.0), (0.2, 1.0)])))[1]),
    ('bad_y_monotone', lambda: (_t().knots(), _raises(lambda: tonecurve.ToneCurve([(0.0, 1.0), (1.0, 0.0)])))[1]),
    ('perf_200k', lambda: _under(lambda: [_t().eval((i % 1000) / 1000.0) for i in range(200000)], 0.2)),
]


@pytest.mark.parametrize("name,check", CASES, ids=[c[0] for c in CASES])
def test_spec(name, check):
    assert check() is True
