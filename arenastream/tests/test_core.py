import math

import pytest

import arenastream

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


def _a():
    return arenastream.ArenaStream(42)

CASES = [
    ('draw_int', lambda: isinstance(_a().draw('e1', 'loot', 10), int)),
    ('draw_range', lambda: (_a().draw('e1', 'loot', 10), 0 <= _a().draw('e1', 'loot', 10) < 10)[1]),
    ('log_grows', lambda: (_a().draw('e1', 'loot', 5), len(_a().log('e1', 'loot')))[1] == 1),
    ('channel_isolated', lambda: (lambda x: (x.draw('e', 'a', 9), x.log('e', 'b'))[1])(arenastream.ArenaStream(3)) == []),
    ('order_independent', lambda: (lambda x: (x.draw('e', 'b', 9), x.draw('e', 'a', 9), x.log('e', 'a'))[2])(arenastream.ArenaStream(7)) == (lambda y: (y.draw('e', 'a', 9), y.log('e', 'a'))[1])(arenastream.ArenaStream(7))),
    ('rounds_sum', lambda: (_a().draw('e', 'a', 5), _a().draw('e', 'b', 5), _a().rounds('e'))[2] == 2),
    ('replay_len', lambda: len(_a().replay([('e', 'a', 5), ('e', 'b', 5)])) == 2),
    ('replay_matches', lambda: _a().replay([('e', 'a', 9)]) == [_a().draw('e', 'a', 9)]),
    ('seed_differs', lambda: arenastream.ArenaStream(1).draw('e', 'a', 1000) != arenastream.ArenaStream(2).draw('e', 'a', 1000)),
    ('empty_entity', lambda: (_a().draw('e', 'a', 1), _raises(lambda: _a().draw('', 'a', 1)))[1]),
    ('empty_channel', lambda: (_a().draw('e', 'a', 1), _raises(lambda: _a().draw('e', '', 1)))[1]),
    ('bad_n', lambda: (_a().draw('e', 'a', 1), _raises(lambda: _a().draw('e', 'a', 0)))[1]),
    ('bool_n', lambda: (_a().draw('e', 'a', 1), _raises(lambda: _a().draw('e', 'a', True)))[1]),
    ('empty_plan', lambda: _a().replay([])),
    ('perf_200k', lambda: _under(lambda: [(_a().draw('e%d' % (i % 200), 'c%d' % (i % 2), 1000), _a().rounds('e%d' % (i % 200))) for i in range(200000)], 0.25)),
]


@pytest.mark.parametrize("name,check", CASES, ids=[c[0] for c in CASES])
def test_spec(name, check):
    assert check() is True
