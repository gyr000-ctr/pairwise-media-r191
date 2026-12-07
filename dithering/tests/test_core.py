import math

import pytest

import dithering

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


IMG = [[float((r * 4 + c) % 8) / 8.0 for c in range(4)] for r in range(4)]


def _d():
    return dithering.Dithering(4)

CASES = [
    ('matrix_shape', lambda: (_d().threshold_matrix(), len(_d().threshold_matrix()))[1] == 4),
    ('matrix_values', lambda: all(0.0 <= v <= 1.0 for row in _d().threshold_matrix() for v in row)),
    ('matrix_unique', lambda: len({v for row in _d().threshold_matrix() for v in row}) == 16),
    ('palette_value', lambda: _d().palette() == 4),
    ('quantize_shape', lambda: (_d().quantize(IMG), len(_d().quantize(IMG)))[1] == 4),
    ('quantize_levels', lambda: all(abs(v * 3 - round(v * 3)) < 1e-9 for row in _d().quantize(IMG) for v in row)),
    ('quantize_range', lambda: all(0.0 <= v <= 1.0 for row in _d().quantize(IMG) for v in row)),
    ('error_small', lambda: (_d().quantize(IMG), _d().error(IMG) < 0.25)[1]),
    ('error_nonneg', lambda: (_d().quantize(IMG), _d().error(IMG))[1] >= 0.0),
    ('flat_stable', lambda: (_d().quantize([[0.0] * 4 for _ in range(4)]), sum(sum(r) for r in _d().quantize([[0.0] * 4 for _ in range(4)])))[1] == 0.0),
    ('bad_levels', lambda: (_d().palette(), _raises(lambda: dithering.Dithering(1)))[1]),
    ('out_of_range', lambda: (_d().quantize(IMG), _raises(lambda: _d().quantize([[1.5]])))[1]),
    ('nan_pixel', lambda: (_d().quantize(IMG), _raises(lambda: _d().quantize([[float('nan')]])))[1]),
    ('empty', lambda: (_d().quantize(IMG), _d().quantize([]) == [])[1]),
    ('perf_200k', lambda: _under(lambda: _d().quantize([[0.5] * 400 for _ in range(500)]), 0.3)),
]


@pytest.mark.parametrize("name,check", CASES, ids=[c[0] for c in CASES])
def test_spec(name, check):
    assert check() is True
