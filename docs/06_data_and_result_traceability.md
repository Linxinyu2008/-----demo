# 数据与结果追溯

## 不可变原始数据

导入文件复制到任务私有目录并计算SHA-256指纹。系统不修改原文件；派生数据使用新版本ID。

## 证据对象

每个正式数值结果必须关联：数据源ID、数据指纹、数据版本、筛选条件、指标定义、统计任务ID、方法ID、参数、工具运行ID和验证状态。

## 依赖关系

```text
source -> dataset_version -> method_run -> result -> chart -> finding
```

任何上游口径、筛选、数据版本或方法参数改变时，下游对象自动标记失效。

## 文字结论约束

结论区分 `observed_fact`、`descriptive_result`、`statistical_association`、`interpretation`、`unverified_hypothesis` 和 `causal_claim`。MVP不允许生成状态为已验证的 `causal_claim`。

