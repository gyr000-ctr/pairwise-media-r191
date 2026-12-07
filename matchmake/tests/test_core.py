import math

import pytest

import matchmake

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


def _m():
    return matchmake.MatchMake(100.0, 10.0)

CASES = [
    ('enqueue_bool', lambda: isinstance(_m().enqueue('a', 1000.0, 0.0), bool)),
    ('waiting_one', lambda: (_m().enqueue('a', 1000.0, 0.0), _m().waiting())[1] == 1),
    ('window_grows', lambda: (_m().window(0.0), _m().window(5.0))[1] > _m().window(0.0)),
    ('window_base', lambda: abs(_m().window(0.0) - 100.0) < 1e-9),
    ('pair_within_window', lambda: (_m().enqueue('a', 1000.0, 0.0), _m().enqueue('b', 1050.0, 0.0), _m().try_match(0.0))[2] == [('a', 'b')]),
    ('no_pair_far', lambda: (_m().enqueue('a', 1000.0, 0.0), _m().enqueue('b', 5000.0, 0.0), _m().try_match(0.0))[2] == []),
    ('expands_match', lambda: (_m().enqueue('a', 1000.0, 0.0), _m().enqueue('b', 5000.0, 0.0), _m().try_match(500.0))[2] == [('a', 'b')]),
    ('waiting_drops', lambda: (_m().enqueue('a', 1000.0, 0.0), _m().enqueue('b', 1050.0, 0.0), _m().try_match(0.0), _m().waiting())[3] == 0),
    ('odd_left_out', lambda: ([_m().enqueue('p%d' % i, 1000.0 + i, 0.0) for i in range(3)], len(_m().try_match(0.0)))[1] == 1),
    ('empty_pair', lambda: _m().try_match(0.0) == []),
    ('dup_enqueue', lambda: (_m().enqueue('a', 1.0, 0.0), _m().enqueue('a', 2.0, 0.0))[1] is False),
    ('empty_player', lambda: (_m().enqueue('a', 1.0, 0.0), _raises(lambda: _m().enqueue('', 1.0, 0.0)))[1]),
    ('nan_rating', lambda: (_m().enqueue('a', 1.0, 0.0), _raises(lambda: _m().enqueue('b', float('nan'), 0.0)))[1]),
    ('bad_bracket', lambda: (_m().waiting(), _raises(lambda: matchmake.MatchMake(0.0, 10.0)))[1]),
    ('perf_100k', lambda: _under(lambda: ([_m().enqueue('p%d' % i, 1000.0 + (i % 50), 0.0) for i in range(20000)] and [_m().try_match(0.0) for _ in range(100000)] and 1), 0.3)),
]


@pytest.mark.parametrize("name,check", CASES, ids=[c[0] for c in CASES])
def test_spec(name, check):
    assert check() is True
