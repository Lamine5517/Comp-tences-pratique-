import unittest

from copilote_admin.contracts import SkillResult, Status
from copilote_admin.workflow import WorkflowState, can_transition, transition


class SkillResultTests(unittest.TestCase):
    def test_result_is_serializable_with_common_contract(self):
        result = SkillResult(
            status=Status.SUCCESS,
            request_id="req-test-001",
            data={"mode": "preview"},
        )

        self.assertEqual(result.to_dict(), {
            "status": "success",
            "request_id": "req-test-001",
            "warnings": [],
            "requires_confirmation": False,
            "next_actions": [],
            "data": {"mode": "preview"},
        })


class WorkflowTests(unittest.TestCase):
    def test_nominal_workflow_path(self):
        state = WorkflowState.DRAFT
        for target in (
            WorkflowState.READY,
            WorkflowState.RUNNING,
            WorkflowState.COMPLETED,
        ):
            state = transition(state, target)
        self.assertEqual(state, WorkflowState.COMPLETED)

    def test_sensitive_step_can_require_review(self):
        self.assertTrue(can_transition(
            WorkflowState.RUNNING,
            WorkflowState.REVIEW_REQUIRED,
        ))
        self.assertTrue(can_transition(
            WorkflowState.REVIEW_REQUIRED,
            WorkflowState.RUNNING,
        ))

    def test_completed_workflow_cannot_restart(self):
        self.assertFalse(can_transition(
            WorkflowState.COMPLETED,
            WorkflowState.RUNNING,
        ))
        with self.assertRaises(ValueError):
            transition(WorkflowState.COMPLETED, WorkflowState.RUNNING)


if __name__ == "__main__":
    unittest.main()
