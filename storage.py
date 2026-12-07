import json
from pathlib import Path
from typing import Optional

from models import Process, WorkflowConnection, WorkflowStep

DATA_FILE = Path(__file__).resolve().parent / "process_data.json"


def load_process(file_path: Optional[Path] = None) -> Process:
    """Load the workflow process from the JSON storage file."""
    target = file_path or DATA_FILE
    if not target.exists():
        raise FileNotFoundError(f"Process data file not found: {target}")
    with target.open("r", encoding="utf-8") as f:
        data = json.load(f)
    return Process(**data)


def save_process(process: Process, file_path: Optional[Path] = None) -> None:
    """Persist the workflow process to the JSON storage file."""
    target = file_path or DATA_FILE
    with target.open("w", encoding="utf-8") as f:
        json.dump(process.model_dump(), f, indent=2)


def generate_step_id(process: Process) -> str:
    """Generate a unique step ID based on existing step IDs."""
    existing_ids = {step.id for step in process.steps}
    index = len(process.steps) + 1
    while f"step-{index}" in existing_ids:
        index += 1
    return f"step-{index}"


def add_step(step: WorkflowStep, file_path: Optional[Path] = None) -> Process:
    """Add a new step, connect it from the previous last step, and save."""
    process = load_process(file_path)
    if any(existing.id == step.id for existing in process.steps):
        raise ValueError(f"Step with id '{step.id}' already exists.")

    if process.steps:
        last_step_id = process.steps[-1].id
        process.connections.append(
            WorkflowConnection(from_step_id=last_step_id, to_step_id=step.id)
        )

    process.steps.append(step)
    save_process(process, file_path)
    return process


def update_step(
    step_id: str, updates: dict, file_path: Optional[Path] = None
) -> Optional[WorkflowStep]:
    """Update an existing step by ID and persist changes."""
    process = load_process(file_path)
    for idx, step in enumerate(process.steps):
        if step.id == step_id:
            updated_data = step.model_dump()
            updated_data.update(updates)
            updated_step = WorkflowStep(**updated_data)
            process.steps[idx] = updated_step
            save_process(process, file_path)
            return updated_step
    return None


def delete_step(step_id: str, file_path: Optional[Path] = None) -> Optional[WorkflowStep]:
    """Delete a step by ID, clean up connections, and persist changes."""
    process = load_process(file_path)
    deleted_step: Optional[WorkflowStep] = None
    remaining_steps = []

    for step in process.steps:
        if step.id == step_id:
            deleted_step = step
        else:
            remaining_steps.append(step)

    if deleted_step is None:
        return None

    process.steps = remaining_steps

    # Remove connections referencing the deleted step and bridge predecessor -> successor
    incoming = [c.from_step_id for c in process.connections if c.to_step_id == step_id]
    outgoing = [c.to_step_id for c in process.connections if c.from_step_id == step_id]
    process.connections = [
        c
        for c in process.connections
        if c.from_step_id != step_id and c.to_step_id != step_id
    ]
    for src in incoming:
        for dst in outgoing:
            if src != dst and not any(
                c.from_step_id == src and c.to_step_id == dst
                for c in process.connections
            ):
                process.connections.append(
                    WorkflowConnection(from_step_id=src, to_step_id=dst)
                )

    save_process(process, file_path)
    return deleted_step
