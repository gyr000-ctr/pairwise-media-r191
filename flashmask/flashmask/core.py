"""闪光掩膜要按连通区域筛：碎亮点要去掉，只留够大的亮区。构造参数 threshold 为 [0,1) 内有限数，min_area 为正整数，否则抛 ValueError。mask(image) 返回 0/1 掩膜；regions() 返回保留区域数；area(i) 返回第 i 个区域面积；dropped() 返回被面积过滤掉的区域数。边界：threshold 越界、min_area 为 0、像素越界、像素 NaN、空图，都要给出确定行为；其中前四类抛 ValueError，空图返回空列表。硬性能：二十万像素 mask 一次总耗时不超过 300 毫秒；朴素做法递归扩张，必然超时。结构性要求：必须维护「待扩张队列 + 已访问位图 + 区域面积表」三张结构，用队列做 8 连通。领域约束：每个保留区域必须 8 连通且面积不小于 min_area，regions 与 area 必须一致。"""


class FlashMask:
    """闪光掩膜要按连通区域筛：碎亮点要去掉，只留够大的亮区。构造参数 threshold 为 [0,1) 内有限数，min_area 为正整数，否则抛 ValueError。mask(image) 返回 0/1 掩膜；regions() 返回保留区域数；area(i) 返回第 i 个区域面积；dropped() 返回被面积过滤掉的区域数。边界：threshold 越界、min_area 为 0、像素越界、像素 NaN、空图，都要给出确定行为；其中前四类抛 ValueError，空图返回空列表。硬性能：二十万像素 mask 一次总耗时不超过 300 毫秒；朴素做法递归扩张，必然超时。结构性要求：必须维护「待扩张队列 + 已访问位图 + 区域面积表」三张结构，用队列做 8 连通。领域约束：每个保留区域必须 8 连通且面积不小于 min_area，regions 与 area 必须一致。"""

    def __init__(self, threshold, min_area):
        """构造"""
        raise NotImplementedError

    def mask(self, image):
        """掩膜"""
        raise NotImplementedError

    def regions(self):
        """区域数"""
        raise NotImplementedError

    def area(self, i):
        """面积"""
        raise NotImplementedError

    def dropped(self):
        """过滤数"""
        raise NotImplementedError
