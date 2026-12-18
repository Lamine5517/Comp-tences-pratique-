from enum import Enum


class WorkflowState(str, Enum):
    DRAFT = "DRAFT"
    READY = "READY"
    RUNNING = "RUNNING"
    REVIEW_REQUIRED = "REVIEW_REQUIRED"
    PAUSED = "PAUSED"
    COMPLETED = "COMPLETED"
    FAILED = "FAILED"
    CANCELLED = "CANCELLED"


_ALLOWED_TRANSITIONS = {
    WorkflowState.DRAFT: {WorkflowState.READY, WorkflowState.CANCELLED},
    WorkflowState.READY: {WorkflowState.RUNNING, WorkflowState.CANCELLED},
    WorkflowState.RUNNING: {
        WorkflowState.REVIEW_REQUIRED,
        WorkflowState.PAUSED,
        WorkflowState.COMPLETED,
        WorkflowState.FAILED,
        WorkflowState.CANCELLED,
    },
    WorkflowState.REVIEW_REQUIRED: {
        WorkflowState.RUNNING,
        WorkflowState.PAUSED,
        WorkflowState.CANCELLED,
    },
    WorkflowState.PAUSED: {WorkflowState.RUNNING, WorkflowState.CANCELLED},
    WorkflowState.COMPLETED: set(),
    WorkflowState.FAILED: set(),
    WorkflowState.CANCELLED: set(),
}


def can_transition(current: WorkflowState, target: WorkflowState) -> bool:
    """Indique si une transition respecte la machine d’états documentée."""
    return target in _ALLOWED_TRANSITIONS[current]


def transition(current: WorkflowState, target: WorkflowState) -> WorkflowState:
    """Retourne le nouvel état ou lève une erreur pour une transition invalide."""
    if not can_transition(current, target):
        raise ValueError(f"Transition interdite : {current.value} -> {target.value}")
    return target
