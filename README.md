# Data Analyst Agent

面向会使用 Python/SQL 的专业数据分析师的本地数据分析 Agent。项目以真实数据、统计方法适用性、结果可追溯和可复现为第一优先级。

## 当前定位

第一版采用：

- 本地 Streamlit 工作台；
- FastAPI 本地后端；
- 单 Agent；
- 有限状态机约束的结构化 Agent Loop；
- DeepSeek V4 Pro 作为首个模型适配器；
- 确定性的 Python/DuckDB 统计工具；
- 人机协作处理指标口径、数据变更和重要统计选择。

第一版不做机器学习，不连接生产数据库，不修改原始数据，不依据观察性关联直接输出因果结论。

## 真实性原则

任何具体数字必须来自成功执行且通过验证的工具结果。生成了代码、发起了工具调用或计划执行分析，都不等于获得了结果。数据不足、方法不适用或执行失败时，系统必须明确说明，不得猜测或补全。

## 目录导航

- `docs/`：产品、Runtime、统计方法、证据链、Web 和评测设计；
- `prompts/`：运行时 Prompt 与策略；
- `method_catalog/`：可由 Runtime 读取的统计方法目录；
- `schemas/`：任务、决策、统计任务和结果契约；
- `src/data_analyst_agent/`：后端、Runtime、服务和本地 Web；
- `tests/`：代码测试、统计误用案例和合成测试数据。

## 安全配置

真实 API 密钥不得写入仓库。复制 `.env.example` 为本机 `.env` 后，在本机填写 `DEEPSEEK_API_KEY`；`.env` 已被 `.gitignore` 排除。

## 启动方式

当前虚拟环境已完成首轮依赖安装。打开两个PowerShell终端，在项目根目录分别运行：

```powershell
.\scripts\run_api.ps1
.\scripts\run_web.ps1
```

后端默认地址为 `http://127.0.0.1:8000`，Web默认地址为Streamlit启动时显示的本地地址。运行完整检查：

```powershell
.\scripts\check.ps1
```

当前里程碑已经实现任务创建、文件只读副本、SHA-256指纹、CSV/Excel/Parquet基础画像、状态持久化和Web展示。LLM统计任务生成与正式统计方法执行是下一里程碑，界面会如实标明尚未接入，不会伪装成已完成。
