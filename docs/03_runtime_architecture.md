# Runtime架构

## 决策

顶层使用单 Agent 的 Stateful Controlled Loop，不采用开放式 ReAct，也不在MVP引入完整Graph框架。

```text
Local Web -> FastAPI -> Agent Loop -> State Machine
                              -> Tool Policy
                              -> Method Catalog
                              -> Deterministic Analysis Library
                              -> Result Validator
                              -> Persistent Task Store
```

## 状态

任务状态为：`received`、`data_inspection`、`problem_formulation`、`needs_user_input`、`planning`、`method_selection`、`execution`、`diagnostics`、`validation`、`reporting`、`completed`、`partially_completed`、`blocked`、`failed`、`cancelled`。

状态机阻止不合法跨越。没有成功读取数据不能进入正式执行；没有统计任务签名不能选择方法；没有通过验证不能完成。

## Loop约束

- 每轮只选择一个动作；
- 动作必须来自白名单；
- 决策必须通过Schema校验；
- 同一工具、相同参数和相同数据版本不得重复调用；
- 重试必须体现参数、路径、字段或方法变化；
- 任务设置最大步数和连续无进展阈值；
- `needs_user_input` 暂停所有依赖待确认事项的动作；
- 只有验证通过的结果能进入 `active_results`。

## Graph的使用边界

具体统计方法内部采用确定性Pipeline；数据版本、结果、图表和结论之间维护依赖DAG。未来固定流程、多Agent或并行审批增加后，再评估Graph编排。

