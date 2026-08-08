import os
from typing import Any

import httpx
import pandas as pd
import streamlit as st

API_URL = os.getenv("DATA_ANALYST_API_URL", "http://127.0.0.1:8000").rstrip("/")
TIMEOUT = 60.0


def api_request(method: str, path: str, **kwargs: Any) -> Any:
    try:
        response = httpx.request(method, f"{API_URL}{path}", timeout=TIMEOUT, **kwargs)
        response.raise_for_status()
        return response.json()
    except httpx.HTTPStatusError as exc:
        detail = exc.response.text
        raise RuntimeError(f"后端返回 {exc.response.status_code}: {detail}") from exc
    except httpx.RequestError as exc:
        raise RuntimeError(f"无法连接本地后端 {API_URL}。请先启动FastAPI服务。") from exc


def render_source(source: dict[str, Any]) -> None:
    profile = source.get("profile") or {}
    st.subheader(source["original_name"])
    st.caption(
        f"source_id: {source['source_id']} · SHA-256: {source['sha256'][:16]}… · "
        f"{source['size_bytes']:,} bytes"
    )

    left, middle, right = st.columns(3)
    left.metric("行数", f"{profile.get('rows', 0):,}")
    middle.metric("列数", f"{profile.get('columns', 0):,}")
    right.metric("重复行", f"{profile.get('duplicate_rows', 0):,}")

    columns = profile.get("column_profiles", [])
    if columns:
        frame = pd.DataFrame(columns)
        frame["missing_rate"] = frame["missing_rate"].map(lambda value: f"{value:.2%}")
        st.dataframe(
            frame[
                [
                    "name",
                    "dtype",
                    "missing_count",
                    "missing_rate",
                    "unique_count",
                    "sensitive_candidate",
                    "examples",
                ]
            ],
            use_container_width=True,
            hide_index=True,
        )


st.set_page_config(page_title="Data Analyst Agent", page_icon="📊", layout="wide")
st.title("Data Analyst Agent")
st.caption("真实数据 · 统计完整性 · 可追溯结果")

try:
    health = api_request("GET", "/health")
    status_text = "已配置" if health["api_key_configured"] else "未配置"
    st.sidebar.success(f"后端在线 · {health['model']}")
    st.sidebar.caption(f"模型API密钥：{status_text}")
except RuntimeError as error:
    st.sidebar.error(str(error))
    st.stop()

st.sidebar.header("分析任务")
with st.sidebar.form("create_task"):
    objective = st.text_area(
        "分析目标",
        placeholder="例如：比较两组连续指标的差异，并报告效应量和置信区间。",
    )
    create_clicked = st.form_submit_button("创建任务", use_container_width=True)

if create_clicked:
    if len(objective.strip()) < 3:
        st.sidebar.warning("请填写清楚的分析目标。")
    else:
        try:
            created = api_request("POST", "/api/tasks", json={"objective": objective.strip()})
            st.session_state["task_id"] = created["task_id"]
            st.rerun()
        except RuntimeError as error:
            st.sidebar.error(str(error))

tasks = api_request("GET", "/api/tasks")
task_options = {f"{task['objective'][:32]} · {task['status']}": task["task_id"] for task in tasks}

if task_options:
    labels = list(task_options)
    selected_index = 0
    current_task_id = st.session_state.get("task_id")
    if current_task_id in task_options.values():
        selected_index = list(task_options.values()).index(current_task_id)
    selected_label = st.sidebar.selectbox("打开任务", labels, index=selected_index)
    st.session_state["task_id"] = task_options[selected_label]
else:
    st.info("先在左侧创建一个分析任务。")
    st.stop()

task_id = st.session_state["task_id"]
task = api_request("GET", f"/api/tasks/{task_id}")

header_left, header_right = st.columns([5, 1])
header_left.subheader(task["objective"])
header_left.caption(f"{task['task_id']} · 当前状态：{task['status']}")
terminal_statuses = {"completed", "cancelled", "failed", "blocked"}
if header_right.button(
    "取消任务",
    use_container_width=True,
    disabled=task["status"] in terminal_statuses,
):
    try:
        api_request("POST", f"/api/tasks/{task_id}/cancel")
        st.rerun()
    except RuntimeError as error:
        st.error(str(error))

data_tab, decision_tab, audit_tab = st.tabs(["数据", "下一步", "审计"])

with data_tab:
    if task["status"] in {"received", "data_inspection"}:
        uploaded = st.file_uploader(
            "导入CSV、Excel或Parquet",
            type=["csv", "xlsx", "xls", "parquet"],
        )
        if uploaded is not None and st.button("保存只读副本并进行数据体检", type="primary"):
            try:
                api_request(
                    "POST",
                    f"/api/tasks/{task_id}/sources",
                    files={"file": (uploaded.name, uploaded.getvalue(), uploaded.type)},
                )
                st.rerun()
            except RuntimeError as error:
                st.error(str(error))

    if task["data_sources"]:
        for source in task["data_sources"]:
            render_source(source)
    else:
        st.info("尚未导入数据。上传的数据会保存为任务内只读副本并计算SHA-256指纹。")

with decision_tab:
    decision = api_request("GET", f"/api/tasks/{task_id}/next-decision")
    st.write(decision["current_goal"])
    st.json(decision)
    if decision["reason_code"] == "HANDLER_NOT_IMPLEMENTED":
        st.info("当前里程碑只实现了任务、真实数据接入与画像；LLM统计任务生成将在下一阶段接入。")

with audit_tab:
    if task["events"]:
        event_rows = [
            {
                "时间": event["created_at"],
                "类型": event["event_type"],
                "说明": event["message"],
                "详情": event["details"],
            }
            for event in task["events"]
        ]
        st.dataframe(pd.DataFrame(event_rows), use_container_width=True, hide_index=True)
    else:
        st.info("暂无审计事件。")
