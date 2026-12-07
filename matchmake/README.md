# matchmake

## 题面（可直接粘贴）

匹配池要随时间放宽分段：等得越久，允许的分数差越大。构造参数 bracket 为正有限数初始分段宽，expand 为正有限数每秒放宽量，否则抛 ValueError。enqueue(player, rating, t) 返回是否入队；try_match(t) 返回本次配对列表 [(a, b)]，同段内按评分接近优先；waiting() 返回等待人数；window(t) 返回当前分段宽。边界：player 为空串、重复入队、rating 为 NaN、t 倒退、bracket 为 0，都要给出确定行为；其中前三类与 bracket 为 0 抛 ValueError，重复入队返回 False，t 倒退抛 ValueError。硬性能：两万玩家、反复 try_match 十万次总耗时不超过 300 毫秒；朴素做法每次两两比较全部玩家，必然超时。结构性要求：必须维护「按评分排序的候选表」，配对只在邻近候选间进行。领域约束：window 必须等于 bracket 加 expand 乘最早等待时长，配对的两名玩家评分差不得超过当时 window。 工作目录为仓库内的 matchmake/。 验收：cd matchmake && python -m pytest tests -q。 实现只允许使用 Python 标准库。

## 运行方式

```bash
cd matchmake && python -m pytest tests -q
```

初始 15 failed（实现前）。仅使用 Python 标准库。

## 字段

- 所属领域：游戏、图形与多媒体
- 子方向：游戏开发
- 任务类型：Bugfix
- 语言/框架：Python 3, pytest
- 环境可复现等级：无外部依赖
