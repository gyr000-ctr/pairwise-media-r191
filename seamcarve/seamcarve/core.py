"""接缝裁剪每次只能删一条最低能量竖缝：宽度必须精确减少，能量还得重算。构造参数 reduce_count 为正整数裁剪次数，否则抛 ValueError。energy(image) 返回梯度能量矩阵；seam(image) 返回当前最低能量竖缝的列号列表；carve(image) 返回裁后的图像（宽减少 reduce_count）；width(image) 返回当前宽。边界：reduce_count 为 0、图为空、行宽不等、像素 NaN、裁剪次数超过宽度，都要给出确定行为；全部抛 ValueError。硬性能：四百万像素、裁剪 20 次总耗时不超过 400 毫秒；朴素做法每步重算全部接缝，必然超时。结构性要求：必须维护「能量矩阵 + 逐行回溯指针」，每步只做一次动态规划与回溯。领域约束：seam 必须是相邻行 col 差不超过 1 的连通路径，且 carve 后宽度必须精确减少 reduce_count。"""


class SeamCarve:
    """接缝裁剪每次只能删一条最低能量竖缝：宽度必须精确减少，能量还得重算。构造参数 reduce_count 为正整数裁剪次数，否则抛 ValueError。energy(image) 返回梯度能量矩阵；seam(image) 返回当前最低能量竖缝的列号列表；carve(image) 返回裁后的图像（宽减少 reduce_count）；width(image) 返回当前宽。边界：reduce_count 为 0、图为空、行宽不等、像素 NaN、裁剪次数超过宽度，都要给出确定行为；全部抛 ValueError。硬性能：四百万像素、裁剪 20 次总耗时不超过 400 毫秒；朴素做法每步重算全部接缝，必然超时。结构性要求：必须维护「能量矩阵 + 逐行回溯指针」，每步只做一次动态规划与回溯。领域约束：seam 必须是相邻行 col 差不超过 1 的连通路径，且 carve 后宽度必须精确减少 reduce_count。"""

    def __init__(self, reduce_count):
        """构造"""
        raise NotImplementedError

    def energy(self, image):
        """能量图"""
        raise NotImplementedError

    def seam(self, image):
        """最低能量缝"""
        raise NotImplementedError

    def carve(self, image):
        """裁剪"""
        raise NotImplementedError

    def width(self, image):
        """宽度"""
        raise NotImplementedError
