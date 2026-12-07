# arenastream

## 题面（可直接粘贴）

同一实体在不同系统里要各自取随机：按 (实体, 通道) 分域，互相不能扰动。构造参数 seed 为非负整数，否则抛 ValueError。draw(entity, channel, n) 返回 [0,n) 整数，channel 非空；log(entity, channel) 返回该域历史；replay(plan) 按 [(entity, channel, n)] 重放返回列表；rounds(entity) 返回该实体总调用数。边界：entity 或 channel 为空串、n 非正、n 为布尔、seed 为负、空 plan，都要给出确定行为；全部抛 ValueError（空 plan 返回空列表）。硬性能：二十万次 draw 分散在两百实体两通道上总耗时不超过 250 毫秒；朴素做法每域重扫全局历史，必然超时。结构性要求：必须维护「(实体, 通道)→子流状态」表，子流由 seed 与两个名字派生。领域约束：同一 (实体, 通道) 序列不受其他任何域调用顺序影响，rounds(entity) 必须等于该实体全部通道调用数之和。 工作目录为仓库内的 arenastream/。 验收：cd arenastream && python -m pytest tests -q。 实现只允许使用 Python 标准库。

## 运行方式

```bash
cd arenastream && python -m pytest tests -q
```

初始 15 failed（实现前）。仅使用 Python 标准库。

## 字段

- 所属领域：游戏、图形与多媒体
- 子方向：游戏开发
- 任务类型：Bugfix
- 语言/框架：Python 3, pytest
- 环境可复现等级：无外部依赖
