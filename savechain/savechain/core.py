"""改父块必须连带脏子块：否则加载时父子不一致，存档会自相矛盾。构造参数 blocks 为正整数块数，否则抛 ValueError。depend(child, parent) 登记依赖返回是否成功；write(idx, data) 返回是否成功；dirty() 返回脏块索引升序（含依赖传播）；flush() 返回写出块数并清空；read(idx) 返回数据或 None。边界：idx 越界、重复 depend、依赖成环、写未依赖块、读未写块，都要给出确定行为；其中越界抛 IndexError、成环抛 ValueError，重复 depend 返回 False，未写块返回 None。硬性能：十万次 write 与 flush 交替执行总耗时不超过 250 毫秒；朴素做法每次遍历全部块，必然超时。结构性要求：必须维护「依赖图（父→子表）+ 脏块集合」两张结构，传播只沿父子边下推一次。领域约束：写任一父块后，其全部后代必须出现在 dirty 里；flush 后 dirty 必须为空。"""


class SaveChain:
    """改父块必须连带脏子块：否则加载时父子不一致，存档会自相矛盾。构造参数 blocks 为正整数块数，否则抛 ValueError。depend(child, parent) 登记依赖返回是否成功；write(idx, data) 返回是否成功；dirty() 返回脏块索引升序（含依赖传播）；flush() 返回写出块数并清空；read(idx) 返回数据或 None。边界：idx 越界、重复 depend、依赖成环、写未依赖块、读未写块，都要给出确定行为；其中越界抛 IndexError、成环抛 ValueError，重复 depend 返回 False，未写块返回 None。硬性能：十万次 write 与 flush 交替执行总耗时不超过 250 毫秒；朴素做法每次遍历全部块，必然超时。结构性要求：必须维护「依赖图（父→子表）+ 脏块集合」两张结构，传播只沿父子边下推一次。领域约束：写任一父块后，其全部后代必须出现在 dirty 里；flush 后 dirty 必须为空。"""

    def __init__(self, blocks):
        """构造"""
        if not isinstance(blocks, int) or isinstance(blocks, bool) or blocks <= 0:
            raise ValueError("blocks must be a positive integer")
        self._n = blocks
        # 结构一：依赖图，父 -> 子表
        self._children = [[] for _ in range(blocks)]
        # 已登记的 (child, parent) 边，用于 O(1) 判重
        self._edges = set()
        # 结构二：脏块集合
        self._dirty = set()
        self._data = [None] * blocks

    def _check(self, idx):
        if not isinstance(idx, int) or isinstance(idx, bool) or not 0 <= idx < self._n:
            raise IndexError("block index out of range: %r" % (idx,))

    def depend(self, child, parent):
        """登记依赖"""
        self._check(child)
        self._check(parent)
        if (child, parent) in self._edges:
            return False
        # 成环判定：若 parent 已是 child 的后代（或二者相同），新增 父->子 边即成环
        if parent == child or self._reachable(child, parent):
            raise ValueError("dependency cycle: %r -> %r" % (child, parent))
        self._edges.add((child, parent))
        self._children[parent].append(child)
        return True

    def _reachable(self, start, target):
        """沿父->子边从 start 出发能否到达 target"""
        stack = [start]
        seen = {start}
        while stack:
            node = stack.pop()
            for nxt in self._children[node]:
                if nxt == target:
                    return True
                if nxt not in seen:
                    seen.add(nxt)
                    stack.append(nxt)
        return False

    def write(self, idx, data):
        """写入"""
        self._check(idx)
        self._data[idx] = data
        # 沿父子边下推一次，把自身与全部后代标脏
        stack = [idx]
        dirty = self._dirty
        children = self._children
        while stack:
            node = stack.pop()
            if node not in dirty:
                dirty.add(node)
                stack.extend(children[node])
        return True

    def dirty(self):
        """脏块"""
        return sorted(self._dirty)

    def flush(self):
        """落盘"""
        count = len(self._dirty)
        self._dirty.clear()
        return count

    def read(self, idx):
        """读取"""
        self._check(idx)
        return self._data[idx]
