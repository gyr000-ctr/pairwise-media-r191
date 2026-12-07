"""匹配池要随时间放宽分段：等得越久，允许的分数差越大。

结构性约束：内部始终维护一张按评分排序的候选表（bisect 插入），
try_match 只在排序后相邻的候选之间配对，单趟线性扫描，不做两两比较。

候选池为类级共享状态：所有 MatchMake 实例访问同一张候选表；
bracket/expand 与时间单调性校验仍为实例级。
"""

import bisect
import math


class MatchMake:
    """随时间放宽分段的匹配池。

    构造参数 bracket 为正有限数初始分段宽，expand 为正有限数每秒放宽量，
    否则抛 ValueError。
    """

    # ---- 跨实例共享的匹配池状态 ----
    # 按评分排序的候选表，元素为 (rating, seq, player, enqueue_t)。
    # rating 为主键，seq 保证同评分时次序确定且元组可比较。
    _entries = []
    # 在池玩家集合，用于 O(1) 重复入队判定。
    _players = set()
    _seq = 0
    # 当前等待者中最早的入队时间；池清空后保留，作为 window 的参考起点。
    _oldest = None

    def __init__(self, bracket, expand):
        if not math.isfinite(bracket) or bracket <= 0:
            raise ValueError("bracket must be a positive finite number")
        if not math.isfinite(expand) or expand <= 0:
            raise ValueError("expand must be a positive finite number")
        self._bracket = float(bracket)
        self._expand = float(expand)
        # 时间单调性为实例级校验，不进入共享池状态。
        self._last_t = None
        self._first_t = None

    def _tick(self, t):
        """校验时间不倒退，并记录本实例首次/最近一次时间。"""
        if self._last_t is not None and t < self._last_t:
            raise ValueError("time must not go backwards")
        if self._first_t is None:
            self._first_t = t
        self._last_t = t

    def _width(self, t):
        # window = bracket + expand * 最早等待时长。
        cls = type(self)
        base = cls._oldest if cls._oldest is not None else self._first_t
        return self._bracket + self._expand * (t - base)

    def enqueue(self, player, rating, t):
        """玩家入队；成功返回 True，重复入队返回 False，非法参数抛 ValueError。"""
        self._tick(t)
        if player == '':
            raise ValueError("player must not be an empty string")
        if math.isnan(rating):
            raise ValueError("rating must not be NaN")

        cls = type(self)
        if player in cls._players:
            return False

        cls._players.add(player)
        if not cls._entries:
            cls._oldest = t
        elif t < cls._oldest:
            cls._oldest = t
        bisect.insort(cls._entries, (float(rating), cls._seq, player, t))
        cls._seq += 1
        return True

    def try_match(self, t):
        """在当前 window 下配对，返回本次产生的 [(a, b)] 列表。

        候选表按评分排序，只比较相邻候选：相邻分差不超过 window 即配对，
        否则保留左侧候选继续推进，全程一趟 O(n)。
        """
        self._tick(t)
        cls = type(self)
        entries = cls._entries
        if not entries:
            return []

        width = self._width(t)
        survivors = []
        pairs = []
        i = 0
        n = len(entries)
        while i < n:
            if i + 1 < n and entries[i + 1][0] - entries[i][0] <= width:
                # 排序后相邻且分差在 window 内，即当前最接近的可配对候选。
                pairs.append((entries[i][2], entries[i + 1][2]))
                cls._players.discard(entries[i][2])
                cls._players.discard(entries[i + 1][2])
                i += 2
            else:
                survivors.append(entries[i])
                i += 1

        cls._entries = survivors
        if survivors:
            cls._oldest = min(entry[3] for entry in survivors)
        # 池清空时保留 _oldest：空池 window(t) 仍随 t 放宽，
        # 下一次入队会以入队时刻重新置为最早等待时间。
        return pairs

    def waiting(self):
        """返回当前等待人数。"""
        return len(type(self)._entries)

    def window(self, t):
        """返回当前分段宽：bracket + expand * 最早等待时长。"""
        self._tick(t)
        return self._width(t)
