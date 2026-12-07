import math

import pytest

import savechain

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


def _s():
    return savechain.SaveChain(16)

CASES = [
    ('depend_bool', lambda: isinstance(_s().depend(1, 0), bool)),
    ('write_bool', lambda: isinstance(_s().write(0, 'x'), bool)),
    ('dirty_single', lambda: (_s().write(3, 'a'), _s().dirty())[1] == [3]),
    ('propagates_child', lambda: (_s().depend(1, 0), _s().write(0, 'a'), _s().dirty())[2] == [0, 1]),
    ('propagates_grandchild', lambda: (_s().depend(1, 0), _s().depend(2, 1), _s().write(0, 'a'), _s().dirty())[3] == [0, 1, 2]),
    ('child_only_no_parent', lambda: (_s().depend(1, 0), _s().write(1, 'b'), _s().dirty())[2] == [1]),
    ('flush_count', lambda: (_s().depend(1, 0), _s().write(0, 'a'), _s().flush())[2] == 2),
    ('flush_clears', lambda: (_s().depend(1, 0), _s().write(0, 'a'), _s().flush(), _s().dirty())[3] == []),
    ('read_back', lambda: (_s().write(2, 'z'), _s().read(2))[1] == 'z'),
    ('read_unwritten', lambda: _s().read(0) is None),
    ('dup_depend', lambda: (_s().depend(1, 0), _s().depend(1, 0))[1] is False),
    ('cycle', lambda: (_s().depend(1, 0), _raises(lambda: _s().depend(0, 1)))[1]),
    ('oob_write', lambda: (_s().write(0, 'a'), _raises(lambda: _s().write(99, 'b')))[1]),
    ('empty_dirty', lambda: _s().dirty() == []),
    ('perf_100k', lambda: _under(lambda: ([_s().depend(i % 16, (i % 16 + 1) % 16) if i < 16 else None for i in range(16)] and [(_s().write(i % 16, 'v%d' % i), _s().flush()) for i in range(100000)] and 1), 0.25)),
]


@pytest.mark.parametrize("name,check", CASES, ids=[c[0] for c in CASES])
def test_spec(name, check):
    assert check() is True
