# FlowMap – ERP Process Mapper

**A lightweight Python-based tool for visualising and analysing enterprise business workflows.**

FlowMap demonstrates how a manufacturing company's procurement process moves across departments, people and enterprise systems. It maps workflow steps, tracks system handoffs, identifies approval stages and highlights potential bottlenecks.

The project is built as a small prototype to explore ERP workflows and demonstrate practical backend development using FastAPI.

## Overview

In an enterprise environment, a single business process often involves multiple departments and software systems.

For example, a procurement workflow may begin with a purchase request from the production team, move through supplier sourcing and management approval, and end with goods receipt and invoice payment.

FlowMap makes this process easier to understand by mapping its stages and analysing how information moves between departments and systems.

## Key Features

- **Workflow Mapping:** View the end-to-end Procurement-to-Payment workflow.
- **Department Mapping:** Identify the departments responsible for each process stage.
- **System Mapping:** Track enterprise systems involved, including ERP and SAP Ariba.
- **Workflow Management:** Add, edit and delete workflow steps.
- **Bottleneck Detection:** Identify steps where actual processing time exceeds expected duration.
- **Ownership Tracking:** Flag workflow steps with missing responsible roles.
- **Handoff Analysis:** Calculate department and system transitions.
- **Workflow Statistics:** View total steps, departments, systems, approval stages and delays.
- **API Documentation:** Explore and test backend endpoints through FastAPI Swagger UI.

## Sample Workflow

The prototype includes a simulated manufacturing procurement process:

1. Purchase Requisition
2. Supplier Sourcing
3. Supplier Verification
4. Manager Approval
5. Purchase Order Creation
6. Goods Receipt
7. Invoice Matching
8. Payment

### Example Analysis

| Metric | Sample Result |
|---|---:|
| Total workflow steps | 8 |
| Departments involved | 4 |
| Enterprise systems | 2 |
| Approval stages | 1 |
| Department handoffs | 5 |
| System handoffs | 2 |
| Delayed steps | 3 |

*Illustrative figures based on the included sample data.*

## Technology Stack

| Technology | Purpose |
|---|---|
| Python | Backend logic and workflow analysis |
| FastAPI | REST API development |
| Pydantic | Data validation and modelling |
| JSON | Sample data and persistence |
| HTML, CSS, JavaScript | Frontend interface |
| Uvicorn | Application server |

## Project Structure

```text
flowmap/
│
├── main.py
├── models.py
├── process_logic.py
├── storage.py
├── process_data.json
├── requirements.txt
│
├── templates/
│   └── index.html
│
└── static/
    ├── style.css
    └── script.js
```

## Getting Started

### 1. Clone the repository

```bash
git clone https://github.com/Suhani0509/ERP-process-mapper.git
cd ERP-process-mapper
```

### 2. Create a virtual environment

**Windows:**

```powershell
python -m venv venv
venv\Scripts\activate
```

**Mac/Linux:**

```bash
python -m venv venv
source venv/bin/activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Start the application

```bash
uvicorn main:app --reload
```

### 5. Open the application

- Application: http://127.0.0.1:8000
- Swagger API Documentation: http://127.0.0.1:8000/docs

## API Overview

The backend exposes REST endpoints for managing and analysing workflow data.

| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/process` | Retrieve process information |
| GET | `/process/steps` | Retrieve workflow steps |
| GET | `/process/steps/{step_id}` | Retrieve a specific step |
| POST | `/process/steps` | Add a workflow step |
| PUT | `/process/steps/{step_id}` | Update a workflow step |
| DELETE | `/process/steps/{step_id}` | Delete a workflow step |
| GET | `/process/analysis` | Retrieve workflow analytics |
| GET | `/process/report` | Generate a process summary |

## How Bottleneck Detection Works

FlowMap uses straightforward Python business rules to analyse workflow performance.

For example:

```python
if actual_duration > expected_duration:
    status = "Delayed"
else:
    status = "Normal"
```

The application also checks for missing process ownership and identifies transitions between departments and enterprise systems.

## Scope and Limitations

- All workflow records are simulated demonstration data.
- SAP and SAP Ariba are represented as system labels; no live ERP integration is implemented.
- Bottleneck detection uses predefined duration comparisons rather than predictive analytics.
- The project is a prototype intended to demonstrate workflow mapping and analysis, not a production ERP platform.

## Motivation

I wanted to explore how enterprise business processes operate beyond simply learning ERP terminology.

FlowMap is a small attempt to understand how departments, people and enterprise systems interact within a business workflow, and how even simple software tools can make those processes easier to visualise and analyse.

**Built with Python, FastAPI and curiosity about enterprise technology.**
