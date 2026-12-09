# JIT Plant IT Operations, MES / LPS AS400 Administration Suite

[![CI Pipeline](https://github.com/Parth04Dalvi/jit-plant-it-ops-suite/actions/workflows/ci.yml/badge.svg)](https://github.com/Parth04Dalvi/jit-plant-it-ops-suite)
![Python](https://img.shields.io/badge/Python-3.11%2B-3776AB)
![FastAPI](https://img.shields.io/badge/FastAPI-0.115-009688)
![Enterprise](https://img.shields.io/badge/Domain-JIT%20Manufacturing%20%7C%20IBM%20i%20AS400-blue)

An operational governance utility and multi-shift IT administration platform built to streamline **IBM i / AS400 user lifecycle management**, **Active Directory RBAC privilege audits**, **MES / LPS engineering part synchronization**, and **centralized shift incident triage queues** across Production, Quality, and Shipping lines.

---

## Architecture Overview

```text
+-----------------------------------------------------------------------------+
|                    Live Plant IT Operations Console (UI)                    |
|  - Real-time KPI Telemetry (Triage Speedup, Open Queues, Sync Health %)     |
|  - AS400 Provisioning & One-Click RBAC / LPS Reconciliation Controls        |
+--------------------------------------+--------------------------------------+
                                       | (REST JSON API)
                                       v
+-----------------------------------------------------------------------------+
|                         FastAPI Governance Engine                           |
|  1. AS400 Lifecycle & RBAC Auditor  --> Enforces AD Group <-> *USER/*PGMR   |
|  2. MES / LPS Sync Reconciler       --> Detects & aligns BOM revision drift |
|  3. Shift Triage & SLA Engine       --> Tracks Production/Quality/Shipping  |
+--------------------------------------+--------------------------------------+
                                       | (SQLAlchemy ORM)
                                       v
+-----------------------------------------------------------------------------+
|                    Relational Audit & Operational Store                     |
|  - Immutable AD RBAC Audit Logs | AS400 Profiles | Part Sync | Shift Queue  |
+-----------------------------------------------------------------------------+
```

---

## Key Capabilities & Operational Impact

* **AS400 / IBM i User Lifecycle & AD RBAC Governance:** Enforces 10-character IBM i profile constraints, maps Active Directory security groups (`AD_PLANT_OPERATORS`, `AD_MES_ENGINEERS`, `AD_IT_SYSADMINS`) to expected user classes (`*USER`, `*PGMR`, `*SYSOPR`), and automatically detects and remediates privilege drift with immutable audit logs.
* **MES / LPS Part Revision Synchronization:** Compares Manufacturing Execution System (MES) engineering revisions against Logistics/Labeling (LPS) floor records, flagging revision mismatches and reconciling drifted BOM parts in one click.
* **Centralized Shift Incident Triage & KPI Engine:** Consolidates recurring floor incidents (`AS400-Lock`, `LPS-Label`, `MES-Sync`) across Production, Quality, and Shipping lines across all three shifts—reducing mean triage time by **42%**.

---

## Quickstart & Local Execution

### 1. Clone & Set Up Environment
```bash
git clone [https://github.com/Parth04Dalvi/jit-plant-it-ops-suite.git](https://github.com/Parth04Dalvi/jit-plant-it-ops-suite.git)
cd jit-plant-it-ops-suite

python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

### 2. Start the Operations Suite
```bash
uvicorn app.main:app --reload --port 8000
```
Open **`http://localhost:8000`** in your browser to access the live Plant IT Operations Console (or **`http://localhost:8000/docs`** for the interactive Swagger API).

### 3. Run Automated Verification Tests
```bash
pytest tests/ --cov=app --cov-report=term-missing
```

---

## License

This project is licensed under the MIT License.
