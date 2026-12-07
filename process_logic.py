from typing import Any, Dict, List

from models import Process, WorkflowStep


def detect_delayed_steps(steps: List[WorkflowStep]) -> List[Dict[str, Any]]:
    """Detect steps where actual duration exceeds expected duration."""
    delayed = []
    for step in steps:
        if step.actual_duration_hours > step.expected_duration_hours:
            delay_hours = round(
                step.actual_duration_hours - step.expected_duration_hours, 2
            )
            delayed.append(
                {
                    "id": step.id,
                    "name": step.name,
                    "department": step.department,
                    "system": step.system,
                    "expected_duration_hours": step.expected_duration_hours,
                    "actual_duration_hours": step.actual_duration_hours,
                    "delay_hours": delay_hours,
                }
            )
    return delayed


def detect_missing_owners(steps: List[WorkflowStep]) -> List[Dict[str, Any]]:
    """Flag steps that have no responsible role assigned."""
    missing = []
    for step in steps:
        if not step.responsible_role or not step.responsible_role.strip():
            missing.append(
                {
                    "id": step.id,
                    "name": step.name,
                    "department": step.department,
                    "system": step.system,
                }
            )
    return missing


def _ordered_steps(process: Process) -> List[WorkflowStep]:
    """Return steps ordered by workflow connections if available, else list order."""
    if not process.connections or len(process.steps) <= 1:
        return process.steps

    step_map = {s.id: s for s in process.steps}
    next_map: Dict[str, str] = {}
    targets = set()
    for conn in process.connections:
        if conn.from_step_id in step_map and conn.to_step_id in step_map:
            if conn.from_step_id not in next_map:
                next_map[conn.from_step_id] = conn.to_step_id
            targets.add(conn.to_step_id)

    starts = [s.id for s in process.steps if s.id not in targets]
    if not starts:
        return process.steps

    ordered: List[WorkflowStep] = []
    visited = set()
    curr: str = starts[0]
    while curr and curr not in visited and curr in step_map:
        visited.add(curr)
        ordered.append(step_map[curr])
        curr = next_map.get(curr, "")

    for step in process.steps:
        if step.id not in visited:
            ordered.append(step)

    return ordered


def identify_department_handoffs(process: Process) -> List[Dict[str, Any]]:
    """Identify department changes between consecutive workflow steps."""
    steps = _ordered_steps(process)
    handoffs = []
    for i in range(len(steps) - 1):
        current_step = steps[i]
        next_step = steps[i + 1]
        if current_step.department != next_step.department:
            handoffs.append(
                {
                    "from_step_id": current_step.id,
                    "from_step_name": current_step.name,
                    "from_department": current_step.department,
                    "to_step_id": next_step.id,
                    "to_step_name": next_step.name,
                    "to_department": next_step.department,
                }
            )
    return handoffs


def identify_system_handoffs(process: Process) -> List[Dict[str, Any]]:
    """Identify enterprise system changes between consecutive workflow steps."""
    steps = _ordered_steps(process)
    handoffs = []
    for i in range(len(steps) - 1):
        current_step = steps[i]
        next_step = steps[i + 1]
        if current_step.system != next_step.system:
            handoffs.append(
                {
                    "from_step_id": current_step.id,
                    "from_step_name": current_step.name,
                    "from_system": current_step.system,
                    "to_step_id": next_step.id,
                    "to_step_name": next_step.name,
                    "to_system": next_step.system,
                }
            )
    return handoffs


def calculate_workflow_statistics(process: Process) -> Dict[str, Any]:
    """Calculate comprehensive workflow metrics, handoffs, delays, and missing owners."""
    steps = process.steps
    departments_involved = sorted({s.department for s in steps if s.department})
    systems_involved = sorted({s.system for s in steps if s.system})
    approval_stages = [
        {
            "id": s.id,
            "name": s.name,
            "department": s.department,
            "responsible_role": s.responsible_role,
        }
        for s in steps
        if s.step_type.lower() == "approval" or "approval" in s.name.lower()
    ]

    total_expected_hours = round(sum(s.expected_duration_hours for s in steps), 2)
    total_actual_hours = round(sum(s.actual_duration_hours for s in steps), 2)
    total_delay_hours = round(max(0.0, total_actual_hours - total_expected_hours), 2)

    delayed_steps = detect_delayed_steps(steps)
    missing_owners = detect_missing_owners(steps)
    department_handoffs = identify_department_handoffs(process)
    system_handoffs = identify_system_handoffs(process)

    return {
        "total_steps": len(steps),
        "departments_involved": departments_involved,
        "systems_involved": systems_involved,
        "approval_stages": approval_stages,
        "department_handoffs": department_handoffs,
        "system_handoffs": system_handoffs,
        "delayed_steps": delayed_steps,
        "steps_with_missing_owners": missing_owners,
        "total_expected_hours": total_expected_hours,
        "total_actual_hours": total_actual_hours,
        "total_delay_hours": total_delay_hours,
    }


def generate_bottleneck_summary(process: Process) -> Dict[str, Any]:
    """Generate a readable summary of workflow performance and potential bottlenecks."""
    stats = calculate_workflow_statistics(process)
    delayed = stats["delayed_steps"]
    missing = stats["steps_with_missing_owners"]
    dept_handoffs = stats["department_handoffs"]
    sys_handoffs = stats["system_handoffs"]

    bottlenecks: List[str] = []
    for item in delayed:
        bottlenecks.append(
            f"Delay at '{item['name']}' ({item['department']} / {item['system']}): "
            f"actual {item['actual_duration_hours']}h vs expected {item['expected_duration_hours']}h "
            f"(+{item['delay_hours']}h)."
        )

    for item in missing:
        bottlenecks.append(
            f"Missing owner at '{item['name']}' ({item['department']} / {item['system']}): "
            f"no responsible role assigned."
        )

    lines = [
        f"Process: {process.name}",
        f"Total Steps: {stats['total_steps']}",
        f"Departments Involved ({len(stats['departments_involved'])}): "
        + (", ".join(stats["departments_involved"]) or "None"),
        f"Systems Involved ({len(stats['systems_involved'])}): "
        + (", ".join(stats["systems_involved"]) or "None"),
        f"Total Expected Duration: {stats['total_expected_hours']}h | "
        f"Total Actual Duration: {stats['total_actual_hours']}h "
        f"(Net Overrun: +{stats['total_delay_hours']}h)",
        f"Department Handoffs: {len(dept_handoffs)} | System Handoffs: {len(sys_handoffs)}",
        f"Approval Stages: {len(stats['approval_stages'])}",
        f"Delayed Steps: {len(delayed)} | Missing Owners: {len(missing)}",
    ]

    if bottlenecks:
        lines.append("")
        lines.append("Identified Bottlenecks & Risks:")
        for b in bottlenecks:
            lines.append(f"- {b}")
    else:
        lines.append("")
        lines.append("No delays or missing owners detected.")

    return {
        "process_id": process.id,
        "process_name": process.name,
        "summary_text": "\n".join(lines),
        "bottlenecks": bottlenecks,
        "statistics": stats,
    }
