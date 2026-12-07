import math

import pytest

import tickfair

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


def _t():
    return tickfair.TickFair(10.0)

CASES = [
    ('add_bool', lambda: isinstance(_t().add('a', 1.0), bool)),
    ('run_sorted', lambda: (_t().add('b', 5.0), _t().add('a', 1.0), _t().run())[2] == ['a', 'b']),
    ('budget_stops', lambda: (_t().add('a', 9.0), _t().add('b', 9.0), _t().run())[2] == ['a']),
    ('skip_waits', lambda: (_t().add('a', 9.0), _t().add('b', 9.0), _t().run(), _t().waited('b'))[3] == 1),
    ('hungry_first', lambda: (lambda x: (x.add('big', 9.0), x.add('small', 1.0), x.run(), x.run())[3][0])(tickfair.TickFair(10.0)) == 'big'),
    ('waited_reset', lambda: (_t().add('a', 1.0), _t().run(), _t().waited('a'))[2] == 0),
    ('used_sum', lambda: (_t().add('a', 4.0), _t().add('b', 4.0), _t().run(), abs(_t().used() - 8.0) < 1e-9)[3]),
    ('skipped_counts', lambda: (_t().add('a', 9.0), _t().add('b', 9.0), _t().run(), _t().skipped())[3] == 1),
    ('zero_budget', lambda: tickfair.TickFair(0.0).run() == []),
    ('dup_add', lambda: (_t().add('a', 1.0), _t().add('a', 2.0))[1] is False),
    ('empty_entity', lambda: (_t().add('a', 1.0), _raises(lambda: _t().add('', 1.0)))[1]),
    ('bad_cost', lambda: (_t().add('a', 1.0), _raises(lambda: _t().add('b', 0.0)))[1]),
    ('nan_cost', lambda: (_t().add('a', 1.0), _raises(lambda: _t().add('b', float('nan'))))[1]),
    ('bad_budget', lambda: (_t().add('a', 1.0), _raises(lambda: tickfair.TickFair(-1.0)))[1]),
    ('perf_100k', lambda: _under(lambda: ([_t().add('e%d' % i, 1.0 + (i % 7)) for i in range(100000)] and [_t().run()] and 1), 0.3)),
]


@pytest.mark.parametrize("name,check", CASES, ids=[c[0] for c in CASES])
def test_spec(name, check):
    assert check() is True
