import math

import pytest

import netrollback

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


def _n():
    return netrollback.NetRollback(4)

CASES = [
    ('save_bool', lambda: isinstance(_n().save(0, 10.0), bool)),
    ('rollback_plain', lambda: (_n().save(0, 10.0), _n().rollback(0))[1] == 10.0),
    ('rollback_with_input', lambda: (_n().save(0, 10.0), _n().push_input(0, 2.5), _n().rollback(0))[2] == 12.5),
    ('rollback_two_inputs', lambda: (_n().save(0, 1.0), _n().push_input(0, 1.0), _n().push_input(0, 2.0), _n().rollback(0))[3] == 4.0),
    ('rollback_missing', lambda: _n().rollback(0) is None),
    ('latest_tick', lambda: (_n().save(0, 1.0), _n().save(1, 2.0), _n().latest())[2] == 1),
    ('input_isolated', lambda: (_n().save(0, 1.0), _n().save(1, 2.0), _n().push_input(1, 5.0), _n().rollback(0))[3] == 1.0),
    ('dropped_count', lambda: ([_n().save(i, float(i)) for i in range(6)], _n().dropped())[1] == 2),
    ('old_evicted', lambda: ([_n().save(i, float(i)) for i in range(6)], _n().rollback(0))[1] is None),
    ('dup_save', lambda: (_n().save(0, 1.0), _n().save(0, 2.0))[1] is False),
    ('negative_tick', lambda: (_n().save(0, 1.0), _raises(lambda: _n().save(-1, 1.0)))[1]),
    ('tick_regress', lambda: (_n().save(5, 1.0), _raises(lambda: _n().save(1, 1.0)))[1]),
    ('nan_delta', lambda: (_n().save(0, 1.0), _raises(lambda: _n().push_input(0, float('nan'))))[1]),
    ('bad_depth', lambda: (_n().latest(), _raises(lambda: netrollback.NetRollback(0)))[1]),
    ('perf_200k', lambda: _under(lambda: [(_n().save(i, float(i)), _n().push_input(i, 0.5), _n().rollback(i)) for i in range(200000)], 0.3)),
]


@pytest.mark.parametrize("name,check", CASES, ids=[c[0] for c in CASES])
def test_spec(name, check):
    assert check() is True
