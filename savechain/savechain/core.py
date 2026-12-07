"""改父块必须连带脏子块：否则加载时父子不一致，存档会自相矛盾。构造参数 blocks 为正整数块数，否则抛 ValueError。depend(child, parent) 登记依赖返回是否成功；write(idx, data) 返回是否成功；dirty() 返回脏块索引升序（含依赖传播）；flush() 返回写出块数并清空；read(idx) 返回数据或 None。边界：idx 越界、重复 depend、依赖成环、写未依赖块、读未写块，都要给出确定行为；其中越界抛 IndexError、成环抛 ValueError，重复 depend 返回 False，未写块返回 None。硬性能：十万次 write 与 flush 交替执行总耗时不超过 250 毫秒；朴素做法每次遍历全部块，必然超时。结构性要求：必须维护「依赖图（父→子表）+ 脏块集合」两张结构，传播只沿父子边下推一次。领域约束：写任一父块后，其全部后代必须出现在 dirty 里；flush 后 dirty 必须为空。"""


class SaveChain:
    """改父块必须连带脏子块：否则加载时父子不一致，存档会自相矛盾。构造参数 blocks 为正整数块数，否则抛 ValueError。depend(child, parent) 登记依赖返回是否成功；write(idx, data) 返回是否成功；dirty() 返回脏块索引升序（含依赖传播）；flush() 返回写出块数并清空；read(idx) 返回数据或 None。边界：idx 越界、重复 depend、依赖成环、写未依赖块、读未写块，都要给出确定行为；其中越界抛 IndexError、成环抛 ValueError，重复 depend 返回 False，未写块返回 None。硬性能：十万次 write 与 flush 交替执行总耗时不超过 250 毫秒；朴素做法每次遍历全部块，必然超时。结构性要求：必须维护「依赖图（父→子表）+ 脏块集合」两张结构，传播只沿父子边下推一次。领域约束：写任一父块后，其全部后代必须出现在 dirty 里；flush 后 dirty 必须为空。"""

    def __init__(self, blocks):
        """构造"""
        raise NotImplementedError

    def depend(self, child, parent):
        """登记依赖"""
        raise NotImplementedError

    def write(self, idx, data):
        """写入"""
        raise NotImplementedError

    def dirty(self):
        """脏块"""
        raise NotImplementedError

    def flush(self):
        """落盘"""
        raise NotImplementedError

    def read(self, idx):
        """读取"""
        raise NotImplementedError
