"""色调曲线必须整体单调：局部极点会让暗部反相，插值要保形。构造参数 points 是升序 (x, y) 序列（x 严格递增、y 单调不减），否则抛 ValueError。eval(x) 返回插值结果；monotone() 返回是否单调不减；knots() 返回节点数；slopes() 返回各节点切线（长度 knots-1）。边界：节点为空、x 不递增、y 非单调、x 越界、x 为 NaN，都要给出确定行为；其中前三类抛 ValueError，越界返回端点值。硬性能：二十万次 eval 总耗时不超过 200 毫秒；朴素做法每次重算全部切线，必然超时。结构性要求：必须维护「节点 + 预计算切线」两张表，eval 只做一次段定位与三次多项式求值。领域约束：曲线必须在节点处精确通过，且区间内不得出现斜率变号（保单调）。"""


class ToneCurve:
    """色调曲线必须整体单调：局部极点会让暗部反相，插值要保形。构造参数 points 是升序 (x, y) 序列（x 严格递增、y 单调不减），否则抛 ValueError。eval(x) 返回插值结果；monotone() 返回是否单调不减；knots() 返回节点数；slopes() 返回各节点切线（长度 knots-1）。边界：节点为空、x 不递增、y 非单调、x 越界、x 为 NaN，都要给出确定行为；其中前三类抛 ValueError，越界返回端点值。硬性能：二十万次 eval 总耗时不超过 200 毫秒；朴素做法每次重算全部切线，必然超时。结构性要求：必须维护「节点 + 预计算切线」两张表，eval 只做一次段定位与三次多项式求值。领域约束：曲线必须在节点处精确通过，且区间内不得出现斜率变号（保单调）。"""

    def __init__(self, points):
        """构造"""
        raise NotImplementedError

    def eval(self, x):
        """求值"""
        raise NotImplementedError

    def monotone(self):
        """是否单调"""
        raise NotImplementedError

    def knots(self):
        """节点数"""
        raise NotImplementedError

    def slopes(self):
        """切线"""
        raise NotImplementedError
