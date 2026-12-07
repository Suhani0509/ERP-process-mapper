const statsGrid = document.getElementById("stats-grid");
const workflowMap = document.getElementById("workflow-map");
const stepsContainer = document.getElementById("steps-container");
const handoffsContainer = document.getElementById("handoffs-container");
const reportOutput = document.getElementById("report-output");
const processSubtitle = document.getElementById("process-subtitle");

const formPanel = document.getElementById("form-panel");
const formTitle = document.getElementById("form-title");
const stepForm = document.getElementById("step-form");
const editStepIdInput = document.getElementById("edit-step-id");

const stepNameInput = document.getElementById("step-name");
const stepDeptInput = document.getElementById("step-department");
const stepSystemInput = document.getElementById("step-system");
const stepRoleInput = document.getElementById("step-role");
const stepTypeInput = document.getElementById("step-type");
const stepExpectedInput = document.getElementById("step-expected");
const stepActualInput = document.getElementById("step-actual");
const stepDescInput = document.getElementById("step-description");

let currentSteps = [];

async function fetchJSON(url, options = {}) {
  const response = await fetch(url, {
    headers: { "Content-Type": "application/json" },
    ...options,
  });
  if (!response.ok) {
    const err = await response.json().catch(() => ({}));
    throw new Error(err.detail || `Request failed (${response.status})`);
  }
  return response.json();
}

function renderStats(analysis) {
  const cards = [
    { label: "Total Steps", value: analysis.total_steps },
    { label: "Departments", value: analysis.departments_involved.length },
    { label: "Systems", value: analysis.systems_involved.length },
    { label: "Approval Stages", value: analysis.approval_stages.length },
    { label: "Dept Handoffs", value: analysis.department_handoffs.length },
    { label: "System Handoffs", value: analysis.system_handoffs.length },
    {
      label: "Delayed Steps",
      value: analysis.delayed_steps.length,
      alert: analysis.delayed_steps.length > 0,
    },
    {
      label: "Missing Owners",
      value: analysis.steps_with_missing_owners.length,
      alert: analysis.steps_with_missing_owners.length > 0,
    },
  ];

  statsGrid.innerHTML = cards
    .map(
      (c) => `
      <div class="stat-card ${c.alert ? "alert" : ""}">
        <div class="stat-label">${c.label}</div>
        <div class="stat-value">${c.value}</div>
      </div>`
    )
    .join("");
}

function renderSteps(steps) {
  if (!steps.length) {
    stepsContainer.innerHTML = "<p>No workflow steps found. Add one to begin.</p>";
    return;
  }

  stepsContainer.innerHTML = steps
    .map((step, index) => {
      const isDelayed = step.actual_duration_hours > step.expected_duration_hours;
      const missingOwner = !step.responsible_role || !step.responsible_role.trim();
      const delayHours = (step.actual_duration_hours - step.expected_duration_hours).toFixed(1);

      const classes = ["step-card"];
      if (isDelayed) classes.push("delayed");
      else if (missingOwner) classes.push("missing-owner");

      return `
        <div id="step-card-${step.id}" class="${classes.join(" ")}">
          <div>
            <div class="step-title">
              ${index + 1}. ${step.name}
              <span class="badge badge-type">${step.step_type}</span>
              ${isDelayed ? `<span class="badge badge-delay">Delayed +${delayHours}h</span>` : ""}
              ${missingOwner ? `<span class="badge badge-owner">Missing Owner</span>` : ""}
            </div>
            <div class="step-meta">
              <span><strong>Department:</strong> ${step.department}</span>
              <span><strong>System:</strong> ${step.system}</span>
              <span><strong>Role:</strong> ${step.responsible_role || "Unassigned"}</span>
              <span><strong>Duration:</strong> ${step.actual_duration_hours}h actual / ${step.expected_duration_hours}h expected</span>
            </div>
            ${step.description ? `<div class="step-desc">${step.description}</div>` : ""}
          </div>
          <div class="step-actions">
            <button class="btn btn-secondary" onclick="openEditForm('${step.id}')">Edit</button>
            <button class="btn btn-danger" onclick="deleteStep('${step.id}')">Delete</button>
          </div>
        </div>
      `;
    })
    .join("");
}

function orderStepsByConnections(steps, connections) {
  if (!connections || !connections.length || steps.length <= 1) {
    return steps;
  }
  const stepMap = new Map(steps.map((s) => [s.id, s]));
  const nextMap = new Map();
  const targets = new Set();
  for (const conn of connections) {
    if (stepMap.has(conn.from_step_id) && stepMap.has(conn.to_step_id)) {
      if (!nextMap.has(conn.from_step_id)) {
        nextMap.set(conn.from_step_id, conn.to_step_id);
      }
      targets.add(conn.to_step_id);
    }
  }
  const start = steps.find((s) => !targets.has(s.id));
  if (!start) return steps;

  const ordered = [];
  const visited = new Set();
  let curr = start.id;
  while (curr && !visited.has(curr) && stepMap.has(curr)) {
    visited.add(curr);
    ordered.push(stepMap.get(curr));
    curr = nextMap.get(curr);
  }
  for (const s of steps) {
    if (!visited.has(s.id)) ordered.push(s);
  }
  return ordered;
}

function renderWorkflowMap(steps, connections) {
  const ordered = orderStepsByConnections(steps, connections);
  if (!ordered.length) {
    workflowMap.innerHTML = "<p>No steps to display.</p>";
    return;
  }

  workflowMap.innerHTML = ordered
    .map((step, index) => {
      const isDelayed = step.actual_duration_hours > step.expected_duration_hours;
      const statusText = isDelayed ? "Delayed" : "Normal";
      const statusClass = isDelayed ? "delayed" : "normal";
      const arrow = index < ordered.length - 1 ? '<span class="map-arrow" aria-hidden="true">&rarr;</span>' : "";

      return `
        <button type="button" class="map-node ${isDelayed ? "delayed" : ""}" onclick="focusStep('${step.id}')">
          <div class="map-node-title">${step.name}</div>
          <div class="map-node-meta">Dept: ${step.department}</div>
          <div class="map-node-meta">System: ${step.system}</div>
          <span class="map-node-status ${statusClass}">${statusText}</span>
        </button>
        ${arrow}
      `;
    })
    .join("");
}

window.focusStep = function (stepId) {
  document.querySelectorAll(".step-card.highlighted").forEach((el) => {
    el.classList.remove("highlighted");
  });
  const card = document.getElementById(`step-card-${stepId}`);
  if (card) {
    card.classList.add("highlighted");
    card.scrollIntoView({ behavior: "smooth", block: "center" });
  }
};

function renderHandoffs(analysis) {
  const deptItems = analysis.department_handoffs
    .map(
      (h) =>
        `<li>${h.from_step_name} (${h.from_department}) &rarr; ${h.to_step_name} (${h.to_department})</li>`
    )
    .join("");

  const sysItems = analysis.system_handoffs
    .map(
      (h) =>
        `<li>${h.from_step_name} (${h.from_system}) &rarr; ${h.to_step_name} (${h.to_system})</li>`
    )
    .join("");

  handoffsContainer.innerHTML = `
    <div class="handoff-group">
      <h3>Department Handoffs (${analysis.department_handoffs.length})</h3>
      <ul>${deptItems || "<li>None</li>"}</ul>
    </div>
    <div class="handoff-group">
      <h3>System Handoffs (${analysis.system_handoffs.length})</h3>
      <ul>${sysItems || "<li>None</li>"}</ul>
    </div>
  `;
}

async function loadAllData() {
  try {
    const [processData, analysisData, reportData] = await Promise.all([
      fetchJSON("/process"),
      fetchJSON("/process/analysis"),
      fetchJSON("/process/report"),
    ]);

    currentSteps = processData.steps;
    processSubtitle.textContent = `${processData.name} — ${processData.description}`;
    renderStats(analysisData);
    renderWorkflowMap(currentSteps, processData.connections);
    renderSteps(currentSteps);
    renderHandoffs(analysisData);
    reportOutput.textContent = reportData.summary_text;
  } catch (error) {
    alert(`Failed to load workflow data: ${error.message}`);
  }
}

function openAddForm() {
  editStepIdInput.value = "";
  formTitle.textContent = "Add Workflow Step";
  stepForm.reset();
  stepExpectedInput.value = "4";
  stepActualInput.value = "4";
  formPanel.classList.remove("hidden");
  formPanel.scrollIntoView({ behavior: "smooth" });
}

window.openEditForm = function (stepId) {
  const step = currentSteps.find((s) => s.id === stepId);
  if (!step) return;

  editStepIdInput.value = step.id;
  formTitle.textContent = `Edit Step: ${step.name}`;
  stepNameInput.value = step.name;
  stepDeptInput.value = step.department;
  stepSystemInput.value = step.system;
  stepRoleInput.value = step.responsible_role || "";
  stepTypeInput.value = step.step_type || "task";
  stepExpectedInput.value = step.expected_duration_hours;
  stepActualInput.value = step.actual_duration_hours;
  stepDescInput.value = step.description || "";
  formPanel.classList.remove("hidden");
  formPanel.scrollIntoView({ behavior: "smooth" });
};

window.deleteStep = async function (stepId) {
  if (!confirm("Delete this workflow step?")) return;
  try {
    await fetchJSON(`/process/steps/${encodeURIComponent(stepId)}`, {
      method: "DELETE",
    });
    await loadAllData();
  } catch (error) {
    alert(`Delete failed: ${error.message}`);
  }
};

stepForm.addEventListener("submit", async (event) => {
  event.preventDefault();
  const stepId = editStepIdInput.value;
  const payload = {
    name: stepNameInput.value.trim(),
    department: stepDeptInput.value.trim(),
    system: stepSystemInput.value.trim(),
    responsible_role: stepRoleInput.value.trim() || null,
    step_type: stepTypeInput.value,
    expected_duration_hours: parseFloat(stepExpectedInput.value),
    actual_duration_hours: parseFloat(stepActualInput.value),
    description: stepDescInput.value.trim(),
  };

  try {
    if (stepId) {
      await fetchJSON(`/process/steps/${encodeURIComponent(stepId)}`, {
        method: "PUT",
        body: JSON.stringify(payload),
      });
    } else {
      await fetchJSON("/process/steps", {
        method: "POST",
        body: JSON.stringify(payload),
      });
    }
    formPanel.classList.add("hidden");
    await loadAllData();
  } catch (error) {
    alert(`Save failed: ${error.message}`);
  }
});

document.getElementById("open-add-btn").addEventListener("click", openAddForm);
document.getElementById("cancel-form-btn").addEventListener("click", () => {
  formPanel.classList.add("hidden");
});
document.getElementById("refresh-btn").addEventListener("click", loadAllData);

loadAllData();
