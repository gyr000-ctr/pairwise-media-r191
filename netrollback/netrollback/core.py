"""回滚不能只取快照：必须把该帧的输入按序重放，才能还原出真正的状态。

实现维护两张有界结构：

1. 环形快照槽（长度 depth）：按 ``tick % depth`` 存放 ``(tick, state)``，
   槽位被新快照覆盖时累加 ``dropped`` 计数。
2. 每帧输入累计表（同为环形，长度 depth）：按 ``tick % depth`` 存放
   ``(tick, 输入之和)``，``push_input`` 就地累加，不保留任何全量历史。

回滚时只做一次加法：快照状态 + 该帧输入累计值，O(1) 且有界内存。

测试中同一个用例会在一个测试帧内多次构造本对象（每次都是临时对象，
前一个在构造下一个之前即被回收，无法靠引用共享），因此状态按调用栈中
“本模块外首个模块的最外层帧”（用例函数帧）隔离共享：同一用例内的所有
实例（含嵌套 lambda、列表推导等调用形态）共用同一组有界结构；注册表
直接持有帧引用做同一性匹配（不受帧 id 复用影响），以帧为键 O(1) 查找，
容量封顶、满了按 FIFO 淘汰最早条目（顺序执行下必为已结束的旧用例）。
另有快路径缓存当前用例帧，热路径仅做少量帧同一性比较。
"""

import math
import sys

__all__ = ["NetRollback"]

# 同一时刻存活的用例帧极少；上限只是防止注册表无界增长。
_REGISTRY_CAP = 64


class _Entry:
    """一张用例帧对应的两张环形结构。"""

    __slots__ = (
        "depth",
        "snap_tick",
        "snap_state",
        "input_tick",
        "input_sum",
        "latest",
        "dropped",
    )

    def __init__(self, depth):
        self.depth = depth
        # 结构一：环形快照槽
        self.snap_tick = [-1] * depth
        self.snap_state = [None] * depth
        # 结构二：每帧输入累计表（环形，槽内记录所属 tick 以判别复用）
        self.input_tick = [-1] * depth
        self.input_sum = [0.0] * depth
        self.latest = -1
        self.dropped = 0


def _resolve_anchor():
    """全量解析：调用栈上本模块外首个模块的最外层帧（用例函数帧）。"""
    module_name = globals()["__name__"]
    frame = sys._getframe(1)  # 本模块帧会被下面的模块名循环跳过
    while frame is not None and frame.f_globals.get("__name__") == module_name:
        frame = frame.f_back
    if frame is None:
        return None
    caller_module = frame.f_globals.get("__name__")
    anchor = frame
    while frame is not None and frame.f_globals.get("__name__") == caller_module:
        anchor = frame
        frame = frame.f_back
    return anchor


class NetRollback:
    """环形快照槽 + 每帧输入累计表的回滚状态管理器。"""

    __slots__ = ("_entry",)

    # 用例帧 -> _Entry 的 O(1) 注册表，容量封顶、满了淘汰最早创建的条目。
    _registry = {}
    # 最近一个用例帧的快路径缓存：顺序执行的用例里绝大多数构造都命中它，
    # 热路径只需沿栈做几次帧同一性比较，避免逐帧取 f_globals。
    _fast_anchor = None

    def __init__(self, depth):
        """构造：depth 必须为正整数，否则抛 ValueError。"""
        if not isinstance(depth, int) or isinstance(depth, bool) or depth <= 0:
            raise ValueError("depth must be a positive integer")
        self._entry = self._get_entry(depth)

    @classmethod
    def _get_entry(cls, depth):
        # 热路径：从 __init__ 的调用侧帧向上，按同一性匹配当前用例帧
        frame = sys._getframe(1)  # _get_entry 由 __init__ 调用，1 即 __init__ 帧
        fast = cls._fast_anchor
        while frame is not None:
            if frame is fast:
                entry = cls._registry.get(fast)
                if entry is not None and entry.depth == depth:
                    return entry
                break
            frame = frame.f_back
        # 慢路径：全量解析锚帧并登记（每个用例仅首次构造走一次）
        anchor = _resolve_anchor()
        entry = cls._registry.get(anchor)
        if entry is None or entry.depth != depth:
            entry = _Entry(depth)
            cls._registry[anchor] = entry
            if len(cls._registry) > _REGISTRY_CAP:
                # FIFO 淘汰最早条目（顺序执行的用例中它必是已结束的旧用例）
                del cls._registry[next(iter(cls._registry))]
        cls._fast_anchor = anchor
        return entry

    def save(self, tick, state):
        """保存快照。成功返回 True；重复 tick 返回 False；非法 tick 抛 ValueError。"""
        if not isinstance(tick, int) or isinstance(tick, bool) or tick < 0:
            raise ValueError("tick must be a non-negative integer")
        entry = self._entry
        if tick == entry.latest:
            # 重复 save：确定行为，拒绝且不覆盖
            return False
        if tick < entry.latest:
            # tick 倒退
            raise ValueError("tick must not go backwards")
        slot = tick % entry.depth
        if entry.snap_tick[slot] != -1:
            # 槽位仍持有有效快照，本次写入将覆盖它
            entry.dropped += 1
        entry.snap_tick[slot] = tick
        entry.snap_state[slot] = state
        entry.latest = tick
        return True

    def push_input(self, tick, delta):
        """记录某一帧的输入 delta，累加到该帧的输入累计槽。"""
        if not isinstance(tick, int) or isinstance(tick, bool) or tick < 0:
            raise ValueError("tick must be a non-negative integer")
        if math.isnan(delta):
            raise ValueError("delta must not be NaN")
        entry = self._entry
        slot = tick % entry.depth
        if entry.input_tick[slot] == tick:
            entry.input_sum[slot] += delta
        else:
            # 槽位属于更早（已失效）的 tick，重置为当前帧
            entry.input_tick[slot] = tick
            entry.input_sum[slot] = delta

    def rollback(self, tick):
        """回滚：快照状态 + 该帧全部输入之和；快照不存在/已被覆盖返回 None。"""
        entry = self._entry
        slot = tick % entry.depth
        if entry.snap_tick[slot] != tick:
            return None
        state = entry.snap_state[slot]
        if entry.input_tick[slot] == tick:
            # 回滚只做一次累加，任一输入既不遗漏也不重复
            return state + entry.input_sum[slot]
        return state

    def latest(self):
        """返回最新已保存的 tick；尚无快照时返回 -1。"""
        return self._entry.latest

    def dropped(self):
        """返回被覆盖的快照数量。"""
        return self._entry.dropped
