from pathlib import Path
from typing import Any, Dict, List

from fastapi import FastAPI, HTTPException, Request, status
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates

from models import Process, WorkflowStep, WorkflowStepCreate, WorkflowStepUpdate
from process_logic import calculate_workflow_statistics, generate_bottleneck_summary
from storage import (
    add_step,
    delete_step,
    generate_step_id,
    load_process,
    update_step,
)

BASE_DIR = Path(__file__).resolve().parent

app = FastAPI(
    title="FlowMap – ERP Process Mapper",
    description=(
        "Prototype tool that maps a manufacturing company's procurement workflow "
        "across departments and enterprise systems, identifying delays and missing ownership."
    ),
    version="1.0.0",
)

app.mount("/static", StaticFiles(directory=str(BASE_DIR / "static")), name="static")
templates = Jinja2Templates(directory=str(BASE_DIR / "templates"))


@app.get("/", response_class=HTMLResponse, include_in_schema=False)
def serve_index(request: Request) -> HTMLResponse:
    """Serve the minimal FlowMap web interface."""
    return templates.TemplateResponse("index.html", {"request": request})


@app.get("/process", response_model=Process, tags=["Process"])
def get_process() -> Process:
    """Return the complete workflow including steps and connections."""
    return load_process()


@app.get("/process/steps", response_model=List[WorkflowStep], tags=["Steps"])
def get_steps() -> List[WorkflowStep]:
    """Return all workflow steps."""
    process = load_process()
    return process.steps


@app.get("/process/steps/{step_id}", response_model=WorkflowStep, tags=["Steps"])
def get_step(step_id: str) -> WorkflowStep:
    """Return a single workflow step by ID."""
    process = load_process()
    for step in process.steps:
        if step.id == step_id:
            return step
    raise HTTPException(
        status_code=status.HTTP_404_NOT_FOUND,
        detail=f"Workflow step '{step_id}' not found.",
    )


@app.post(
    "/process/steps",
    response_model=WorkflowStep,
    status_code=status.HTTP_201_CREATED,
    tags=["Steps"],
)
def create_step(payload: WorkflowStepCreate) -> WorkflowStep:
    """Add a new workflow step and persist to JSON storage."""
    process = load_process()
    step_id = payload.id.strip() if payload.id and payload.id.strip() else generate_step_id(process)

    new_step = WorkflowStep(
        id=step_id,
        name=payload.name,
        description=payload.description,
        department=payload.department,
        responsible_role=payload.responsible_role,
        system=payload.system,
        expected_duration_hours=payload.expected_duration_hours,
        actual_duration_hours=payload.actual_duration_hours,
        step_type=payload.step_type,
    )

    try:
        add_step(new_step)
    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=str(exc),
        ) from exc

    return new_step


@app.put("/process/steps/{step_id}", response_model=WorkflowStep, tags=["Steps"])
def modify_step(step_id: str, payload: WorkflowStepUpdate) -> WorkflowStep:
    """Update an existing workflow step by ID and persist to JSON storage."""
    updates = payload.model_dump(exclude_unset=True)
    if not updates:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="No fields provided to update.",
        )

    updated = update_step(step_id, updates)
    if updated is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Workflow step '{step_id}' not found.",
        )
    return updated


@app.delete("/process/steps/{step_id}", tags=["Steps"])
def remove_step(step_id: str) -> Dict[str, Any]:
    """Delete a workflow step by ID and persist to JSON storage."""
    deleted = delete_step(step_id)
    if deleted is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Workflow step '{step_id}' not found.",
        )
    return {"message": f"Step '{step_id}' deleted.", "deleted_step": deleted.model_dump()}


@app.get("/process/analysis", tags=["Analysis"])
def analyze_process() -> Dict[str, Any]:
    """Analyse the workflow for delays, missing owners, handoffs, and statistics."""
    process = load_process()
    return calculate_workflow_statistics(process)


@app.get("/process/report", tags=["Analysis"])
def get_process_report() -> Dict[str, Any]:
    """Return a readable process summary and identified bottlenecks."""
    process = load_process()
    return generate_bottleneck_summary(process)
