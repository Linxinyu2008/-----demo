from data_analyst_agent.domain.models import AgentAction, AgentDecision, TaskState, TaskStatus


class ControlledAgentLoop:
    """Deterministic shell for the future LLM decision step.

    The LLM will propose an AgentDecision. This class validates state/action compatibility
    before any tool is allowed to execute. The MVP currently exposes the safe initial action.
    """

    def next_safe_decision(self, task: TaskState) -> AgentDecision:
        if task.status == TaskStatus.RECEIVED and not task.data_sources:
            return AgentDecision(
                current_state=task.status,
                current_goal="获取并检查真实数据源",
                next_action=AgentAction.REQUEST_USER_CONFIRMATION,
                action_input={"question": "请上传CSV、Excel或Parquet数据文件。"},
                reason_code="NO_DATA_SOURCE",
                requires_user_confirmation=True,
                expected_state_after_action=TaskStatus.DATA_INSPECTION,
            )

        if task.status == TaskStatus.PROBLEM_FORMULATION:
            return AgentDecision(
                current_state=task.status,
                current_goal="将用户问题转换为统计任务签名",
                next_action=AgentAction.BUILD_STATISTICAL_TASK,
                reason_code="DATA_PROFILE_READY",
                requires_user_confirmation=False,
                expected_state_after_action=TaskStatus.PLANNING,
            )

        return AgentDecision(
            current_state=task.status,
            current_goal="等待当前状态对应的已实现处理器",
            next_action=AgentAction.REQUEST_USER_CONFIRMATION,
            action_input={"question": "当前步骤尚未接入正式处理器。"},
            reason_code="HANDLER_NOT_IMPLEMENTED",
            requires_user_confirmation=True,
            expected_state_after_action=None,
        )
