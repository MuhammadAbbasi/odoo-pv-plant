# odoo-pv-plant

Odoo 18.0 suite for Photovoltaic (PV) Plant Management and Construction Site Inspections, designed by **A176LAB S.r.l.**

## Project Modules

This repository contains custom Odoo modules integrated to streamline PV plant operation and field services:

1. **[fv_monitoraggio](file:///c:/Users/opnc/Desktop/odoo-docker/fv_monitoraggio):** Backoffice SCADA platform logging, performance monitoring, string and tracker checks, and production reporting.
2. **[fv_interventi](file:///c:/Users/opnc/Desktop/odoo-docker/fv_interventi):** Field-service application optimized for tablets and mobile devices with georeferenced photos, materials, and kanban tracking.
3. **[fv_link](file:///c:/Users/opnc/Desktop/odoo-docker/fv_link):** The bridge module that connects SCADA sessions/anomalies with field service interventions.
4. **[sopralluogo_v2](file:///c:/Users/opnc/Desktop/odoo-docker/sopralluogo_v2):** Construction site inspection, security checklist, and DL/CSE report compiler.

---

## Getting Started

### 1. Prerequisites
- Docker & Docker Compose installed.
- Git.

### 2. Setup Configuration
Copy the template `.env.example` file to `.env` and edit configurations if necessary:
```bash
cp .env.example .env
```

### 3. Spin up the Containers
Run Docker Compose:
```bash
docker compose up -d
```
Access the instance on http://localhost:8069.

---

## Detailed Documentation

For a full breakdown of the system architecture, module relationships, and workflows, see **[WORKING_PRINCIPLES.md](file:///c:/Users/opnc/Desktop/odoo-docker/WORKING_PRINCIPLES.md)**.
