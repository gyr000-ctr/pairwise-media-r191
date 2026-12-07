import math

import pytest

import flashmask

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


IMG = [[0.0, 0.9, 0.0], [0.0, 0.9, 0.0], [0.0, 0.0, 0.0]]


def _f():
    return flashmask.FlashMask(0.5, 2)

CASES = [
    ('mask_list', lambda: isinstance(_f().mask(IMG), list)),
    ('mask_shape', lambda: (_f().mask(IMG), len(_f().mask(IMG)))[1] == 3),
    ('region_kept', lambda: (_f().mask(IMG), _f().regions())[1] == 1),
    ('area_value', lambda: (_f().mask(IMG), _f().area(0))[1] == 2),
    ('small_dropped', lambda: (_f().mask([[0.9, 0.0], [0.0, 0.0]]), _f().dropped())[1] >= 1),
    ('small_removed', lambda: (_f().mask([[0.9, 0.0], [0.0, 0.0]]), _f().regions())[1] == 0),
    ('flat_no_region', lambda: (_f().mask([[0.0] * 4 for _ in range(4)]), _f().regions())[1] == 0),
    ('threshold_range', lambda: (_f().regions(), _raises(lambda: flashmask.FlashMask(1.0, 2)))[1]),
    ('bad_area', lambda: (_f().regions(), _raises(lambda: flashmask.FlashMask(0.5, 0)))[1]),
    ('out_of_range', lambda: (_f().mask(IMG), _raises(lambda: _f().mask([[1.5]])))[1]),
    ('nan_pixel', lambda: (_f().mask(IMG), _raises(lambda: _f().mask([[float('nan')]])))[1]),
    ('empty', lambda: (_f().mask(IMG), _f().mask([]) == [])[1]),
    ('two_regions', lambda: (_f().mask([[0.9, 0.0, 0.9], [0.9, 0.0, 0.9]]), _f().regions())[1] == 2),
    ('deterministic', lambda: (_f().mask(IMG) == _f().mask(IMG))),
    ('perf_200k', lambda: _under(lambda: _f().mask([[0.9 if (r + c) % 3 else 0.0 for c in range(400)] for r in range(500)]), 0.3)),
]


@pytest.mark.parametrize("name,check", CASES, ids=[c[0] for c in CASES])
def test_spec(name, check):
    assert check() is True
