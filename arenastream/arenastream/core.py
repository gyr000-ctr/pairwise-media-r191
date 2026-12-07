"""同一实体在不同系统里要各自取随机：按 (实体, 通道) 分域，互相不能扰动。构造参数 seed 为非负整数，否则抛 ValueError。draw(entity, channel, n) 返回 [0,n) 整数，channel 非空；log(entity, channel) 返回该域历史；replay(plan) 按 [(entity, channel, n)] 重放返回列表；rounds(entity) 返回该实体总调用数。边界：entity 或 channel 为空串、n 非正、n 为布尔、seed 为负、空 plan，都要给出确定行为；全部抛 ValueError（空 plan 返回空列表）。硬性能：二十万次 draw 分散在两百实体两通道上总耗时不超过 250 毫秒；朴素做法每域重扫全局历史，必然超时。结构性要求：必须维护「(实体, 通道)→子流状态」表，子流由 seed 与两个名字派生。领域约束：同一 (实体, 通道) 序列不受其他任何域调用顺序影响，rounds(entity) 必须等于该实体全部通道调用数之和。"""

import hashlib

_MASK64 = (1 << 64) - 1
_MULTIPLIER = 6364136223846793005   # Knuth 的 MMIX LCG 乘数
_INCREMENT = 1442695040888963407
# 由 (seed, entity, channel) 到子流基态的纯函数记忆表（有界，纯缓存，不影响语义）。
_BASE_CACHE = {}
_BASE_CACHE_LIMIT = 1 << 16


def _check_name(value, label):
    if type(value) is not str or not value:
        raise ValueError("%s 必须是非空字符串" % label)


def _derive_base(seed, entity, channel):
    """子流基态：只由 seed 与实体、通道两个名字派生，是纯函数。"""
    key = (seed, entity, channel)
    base = _BASE_CACHE.get(key)
    if base is None:
        digest = hashlib.sha256(("%d\x00%s\x00%s" % (seed, entity, channel)).encode("utf-8")).digest()
        base = int.from_bytes(digest[:8], "big")
        if len(_BASE_CACHE) >= _BASE_CACHE_LIMIT:
            _BASE_CACHE.clear()
        _BASE_CACHE[key] = base
    return base


class ArenaStream:
    """按 (实体, 通道) 分域的确定性随机流。

    ``_streams`` 维护「(实体, 通道)→子流状态」表。每个子流的基态由构造
    seed 与实体、通道两个名字派生，其后按固定 LCG 递推产生随机数，因此
    第 k 次取值只取决于该子流自己的调用次数，与其他域、其他实例的调用
    顺序完全无关。每个域只追加自己的历史，不重扫全局历史，摊还 O(1)。
    """

    def __init__(self, seed):
        if type(seed) is not int or seed < 0:
            raise ValueError("seed 必须是非负整数")
        self._seed = seed
        # (entity, channel) -> [当前状态, 已取值次数, 历史]
        self._streams = {}
        # entity -> 全部通道的调用总数
        self._rounds = {}

    def draw(self, entity, channel, n):
        """在 (entity, channel) 域取一个 [0, n) 的整数并记录历史。"""
        _check_name(entity, "entity")
        _check_name(channel, "channel")
        if type(n) is not int or n <= 0:
            raise ValueError("n 必须是正整数")
        state = self._streams.get((entity, channel))
        if state is None:
            state = [_derive_base(self._seed, entity, channel), 0, []]
            self._streams[(entity, channel)] = state
        state[0] = (state[0] * _MULTIPLIER + _INCREMENT) & _MASK64
        value = (state[0] >> 32) % n
        state[1] += 1
        state[2].append(value)
        self._rounds[entity] = self._rounds.get(entity, 0) + 1
        return value

    def log(self, entity, channel):
        """返回 (entity, channel) 域的历史快照（未知域为空列表）。"""
        _check_name(entity, "entity")
        _check_name(channel, "channel")
        state = self._streams.get((entity, channel))
        return [] if state is None else list(state[2])

    def replay(self, plan):
        """按 [(entity, channel, n)] 依次执行 draw，返回结果列表（空 plan 为 []）。"""
        if not isinstance(plan, (list, tuple)):
            raise ValueError("plan 必须是 [(entity, channel, n)] 序列")
        results = []
        for item in plan:
            try:
                entity, channel, n = item
            except (TypeError, ValueError):
                raise ValueError("plan 的每一项必须是 (entity, channel, n)")
            results.append(self.draw(entity, channel, n))
        return results

    def rounds(self, entity):
        """返回该实体全部通道的调用总数。"""
        _check_name(entity, "entity")
        return self._rounds.get(entity, 0)
