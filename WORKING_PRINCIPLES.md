# Working Principles: Odoo PV Plant Management (`odoo-pv-plant`)

This document outlines the architecture, components, and working principles of the **odoo-pv-plant** repository.

---

## 1. Project Overview & Architecture

The project is an Odoo 18.0-based ERP and Field Service solution designed to monitor photovoltaic (PV) plants, manage field maintenance interventions, and conduct construction site inspections (`sopralluogo`).

The environment is containerized using Docker and Postgres:

```
                  ┌────────────────────────┐
                  │      Docker Host       │
                  │                        │
  [Port 8069] ───►│   ┌────────────────┐   │
                  │   │  Odoo (v18.0)  │   │
                  │   └───────┬────────┘   │
                  │           │ (odoo-net) │
                  │   ┌───────▼────────┐   │
                  │   │ Postgres (v15) │   │
                  │   └────────────────┘   │
                  └────────────────────────┘
```

- **Database:** PostgreSQL 15 container (`odoo-db`), storing ERP data.
- **Application Server:** Odoo 18.0 container (`odoo-test-instance`), serving the web UI and running business logic.
- **Addons Volume:** Mounts custom modules from the host directory (configured via `ODOO_ADDONS_PATH`) into `/mnt/extra-addons` inside the Odoo container.

---

## 2. Core Functional Modules

The repository contains four core custom Odoo modules developed by A176LAB S.r.l.:

```mermaid
graph TD
    %% Styling
    classDef main fill:#3a86c8,stroke:#1a5276,stroke-width:2px,color:#fff;
    classDef bridge fill:#f39c12,stroke:#d35400,stroke-width:2px,color:#fff;
    classDef inspection fill:#2ecc71,stroke:#27ae60,stroke-width:2px,color:#fff;

    subgraph "PV Plant Management Ecosystem"
        M[fv_monitoraggio<br>SCADA Monitoring]
        I[fv_interventi<br>Field Service Interventions]
        L[fv_link<br>Bridge Module]
    end

    subgraph "Construction Management"
        S[sopralluogo_v2<br>Site Inspections & CSE]
    end

    %% Relationships
    M <--> L
    I <--> L
    L -->|SCADA Session/Anomaly| I

    class M,I main;
    class L bridge;
    class S inspection;
```

### A. `fv_monitoraggio` (SCADA Monitoring)
- **Purpose:** Backoffice remote monitoring of PV systems.
- **Key Features:**
  - SCADA platform access logs (timestamps and operator audit trails).
  - Inverter production logs, fault codes, and alarms.
  - String-level and solar tracker monitoring.
  - Snapshot attachment capability for troubleshooting.
  - Weekly and monthly performance reporting per plant.
- **Dependencies:** `base`, `web`, `mail`.

### B. `fv_interventi` (Field Interventions)
- **Purpose:** Field service intervention management.
- **Key Features:**
  - Mobile-responsive interface optimized for field engineers on tablets and smartphones.
  - Material and spare part tracking (codes and quantity validation).
  - Georeferenced photographs (automatic coordinates capture).
  - Weekly/monthly reports per system.
  - Kanban workflows for tracking intervention progression.
- **Dependencies:** `base`, `web`, `mail`, `fleet`.

### C. `fv_link` (The Bridge Module)
- **Purpose:** Bidirectional connection linking `fv_monitoraggio` and `fv_interventi`.
- **Key Features:**
  - **SCADA-to-Field Flow:** Allows generating field service requests directly from a SCADA session or detected anomaly with a single click.
  - **Monitoring History Integration:** Renders linked pre- and post-SCADA monitoring logs inside the intervention form.
  - **Smart Buttons:** Adds bi-directional navigation buttons allowing users to easily hop between interventions and SCADA logs.

### D. `sopralluogo_v2` (Site Inspections)
- **Purpose:** Construction site inspections, CSE (Safety Coordinator), and Works Management (DL) logbook.
- **Key Features:**
  - Managing site visits, reports, and security checklists.
  - Mobile/tablet-optimized wizards for easy field input.
  - GPS widget integration.
  - Automatic email notifications and cron jobs for follow-up reminders.
- **Dependencies:** `base`, `web`, `mail`, `project`.

---

## 3. Operational Workflow

```
   [SCADA Monitor Log] ──► [Anomaly Detected] 
                                  │
                                  ▼ (fv_link Smart Button)
   [Field Work Completed] ◄── [Field Intervention Created]
```

1. **Backoffice Analysis (`fv_monitoraggio`):** Operators log into SCADA, notice lower string yields or an inverter fault code, and log an anomaly.
2. **Bridge Activation (`fv_link`):** The operator clicks the "Generate Intervention" button from the anomaly log.
3. **Dispatch & Field Execution (`fv_interventi`):** The field engineer receives the intervention order on their mobile device, performs repairs, logs part usage, takes geotagged pictures, and completes the checklist.
4. **Closing the Loop:** The system connects the post-intervention SCADA session to the intervention log, verifying that the issue was resolved (e.g., normal string yields returned).

---

## 4. Run & Configuration Guide

### Environment Variables (`.env`)
The Docker environment relies on `.env` settings. Customize your environment using the template `.env.example`:

| Variable | Description | Default |
| :--- | :--- | :--- |
| `POSTGRES_USER` | DB Administrator Username | `odoo` |
| `POSTGRES_PASSWORD` | DB Administrator Password | `odoo` |
| `POSTGRES_DB` | Default database name | `postgres` |
| `ODOO_PORT` | Port exposed to the host machine | `8069` |
| `ODOO_ADDONS_PATH` | Host path pointing to custom modules | `./` (workspace root) |

### Deployment Commands

**Start containers in background:**
```bash
docker compose up -d
```

**Check logs:**
```bash
docker compose logs -f odoo
```

**Stop containers:**
```bash
docker compose down
```

---

## 5. Cleaning Up Typo Folders

Three empty directory trees created via command-line expansion syntax errors exist in the source folders. You can safely delete them:

- `fv_interventi/{models,views,security,data,report,static`
- `fv_link/{models,views,security}`
- `sopralluogo_v2/{models,views,wizards,report,security,data,static`

To clean them up via Windows PowerShell, run:
```powershell
Remove-Item -Recurse -Force -Path ".\fv_interventi\`{*"
Remove-Item -Recurse -Force -Path ".\fv_link\`{*"
Remove-Item -Recurse -Force -Path ".\sopralluogo_v2\`{*"
```
