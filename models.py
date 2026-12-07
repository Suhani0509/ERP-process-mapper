from typing import List, Optional
from pydantic import BaseModel, Field


class WorkflowStep(BaseModel):
    """Represents a single step in a business workflow."""

    id: str
    name: str
    description: str = ""
    department: str
    responsible_role: Optional[str] = None
    system: str
    expected_duration_hours: float = Field(ge=0)
    actual_duration_hours: float = Field(ge=0)
    step_type: str = "task"


class WorkflowStepCreate(BaseModel):
    """Payload for creating a new workflow step."""

    id: Optional[str] = None
    name: str
    description: str = ""
    department: str
    responsible_role: Optional[str] = None
    system: str
    expected_duration_hours: float = Field(ge=0)
    actual_duration_hours: float = Field(ge=0)
    step_type: str = "task"


class WorkflowStepUpdate(BaseModel):
    """Payload for updating an existing workflow step."""

    name: Optional[str] = None
    description: Optional[str] = None
    department: Optional[str] = None
    responsible_role: Optional[str] = None
    system: Optional[str] = None
    expected_duration_hours: Optional[float] = Field(default=None, ge=0)
    actual_duration_hours: Optional[float] = Field(default=None, ge=0)
    step_type: Optional[str] = None


class WorkflowConnection(BaseModel):
    """Represents a directed transition between two workflow steps."""

    from_step_id: str
    to_step_id: str
    label: Optional[str] = None


class Process(BaseModel):
    """Represents the complete workflow process, its steps, and connections."""

    id: str
    name: str
    description: str = ""
    steps: List[WorkflowStep] = Field(default_factory=list)
    connections: List[WorkflowConnection] = Field(default_factory=list)
