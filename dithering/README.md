# dithering

## 题面（可直接粘贴）

色深不够时要用有序抖动：阈值矩阵决定图案，量化误差得压住。构造参数 levels 取 2 到 256 的整数，否则抛 ValueError。threshold_matrix() 返回 4x4 归一化 Bayer 矩阵（嵌套列表）；quantize(image) 返回量化后图像；error(image) 返回平均量化误差；palette() 返回量化级数。边界：levels 越界、像素越界、像素 NaN、空图，都要给出确定行为；其中前三类抛 ValueError，空图返回空列表。硬性能：二十万像素 quantize 总耗时不超过 300 毫秒；朴素做法每像素重算阈值，必然超时。结构性要求：必须维护「4x4 阈值矩阵 + 量化步长」两张表，每像素只做一次查表与取整。领域约束：量化结果必须落在 levels 个离散级别上，且平均绝对误差必须小于 1 除以 levels。 工作目录为仓库内的 dithering/。 验收：cd dithering && python -m pytest tests -q。 实现只允许使用 Python 标准库。

## 运行方式

```bash
cd dithering && python -m pytest tests -q
```

初始 15 failed（实现前）。仅使用 Python 标准库。

## 字段

- 所属领域：游戏、图形与多媒体
- 子方向：图像处理
- 任务类型：Bugfix
- 语言/框架：Python 3, pytest
- 环境可复现等级：无外部依赖
