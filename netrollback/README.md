# netrollback

## 题面（可直接粘贴）

回滚不能只取快照：必须把该帧的输入按序重放，才能还原出真正的状态。构造参数 depth 为正整数快照深度，否则抛 ValueError。save(tick, state) 返回是否成功；push_input(tick, delta) 记录该帧输入；rollback(tick) 返回还原状态（快照状态加上该帧全部输入之和）；latest() 返回最新 tick；dropped() 返回被覆盖快照数。边界：tick 为负、tick 倒退、重复 save、delta 为 NaN、回滚已被覆盖的 tick，都要给出确定行为；其中前三类抛 ValueError 或返回 False，重复 save 返回 False，已被覆盖返回 None。硬性能：二十万次 push_input 与 rollback 交替执行总耗时不超过 300 毫秒；朴素做法保留全部历史，必然超时。结构性要求：必须维护「环形快照槽 + 每帧输入累计表」两张结构，回滚只做一次累加。领域约束：rollback 结果必须严格等于该帧快照状态加上该帧所有输入之和，任一输入都不得遗漏或重复。 工作目录为仓库内的 netrollback/。 验收：cd netrollback && python -m pytest tests -q。 实现只允许使用 Python 标准库。

## 运行方式

```bash
cd netrollback && python -m pytest tests -q
```

初始 15 failed（实现前）。仅使用 Python 标准库。

## 字段

- 所属领域：游戏、图形与多媒体
- 子方向：游戏开发
- 任务类型：Bugfix
- 语言/框架：Python 3, pytest
- 环境可复现等级：无外部依赖
