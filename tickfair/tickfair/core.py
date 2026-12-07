"""按代价贪心会饿死大实体：必须让等得久的先跑，否则大对象永远排不上。构造参数 budget 为非负有限数，否则抛 ValueError。add(entity, cost) 返回是否成功，cost 为正有限数；run() 返回本帧执行列表（先按等待帧数降序、再按代价升序、再按名升序）；skipped() 返回本帧跳过数；used() 返回花费；waited(entity) 返回累计等待帧数。边界：entity 为空串、cost 非正、重复 add、预算为 0、cost 为 NaN，都要给出确定行为；其中前两类与 NaN 抛 ValueError，重复 add 返回 False，预算为 0 时 run 返回空列表且全体等待数加一。硬性能：十万实体上 run 一次总耗时不超过 300 毫秒；朴素做法每轮重扫全部实体，必然超时。结构性要求：必须维护「等待帧数→实体桶」+「按代价排序索引」两张结构，run 只按桶序取。领域约束：被执行者等待数清零、被跳过者等待数加一；同一等待档内必须按代价升序取，且 used 不超 budget。"""


class TickFair:
    """按代价贪心会饿死大实体：必须让等得久的先跑，否则大对象永远排不上。构造参数 budget 为非负有限数，否则抛 ValueError。add(entity, cost) 返回是否成功，cost 为正有限数；run() 返回本帧执行列表（先按等待帧数降序、再按代价升序、再按名升序）；skipped() 返回本帧跳过数；used() 返回花费；waited(entity) 返回累计等待帧数。边界：entity 为空串、cost 非正、重复 add、预算为 0、cost 为 NaN，都要给出确定行为；其中前两类与 NaN 抛 ValueError，重复 add 返回 False，预算为 0 时 run 返回空列表且全体等待数加一。硬性能：十万实体上 run 一次总耗时不超过 300 毫秒；朴素做法每轮重扫全部实体，必然超时。结构性要求：必须维护「等待帧数→实体桶」+「按代价排序索引」两张结构，run 只按桶序取。领域约束：被执行者等待数清零、被跳过者等待数加一；同一等待档内必须按代价升序取，且 used 不超 budget。"""

    def __init__(self, budget):
        """构造"""
        raise NotImplementedError

    def add(self, entity, cost):
        """登记"""
        raise NotImplementedError

    def run(self):
        """执行"""
        raise NotImplementedError

    def skipped(self):
        """跳过数"""
        raise NotImplementedError

    def used(self):
        """花费"""
        raise NotImplementedError

    def waited(self, entity):
        """等待帧数"""
        raise NotImplementedError
