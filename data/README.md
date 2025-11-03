# Aegis-9 Data Folder README

## Overview

The `/data/` folder is the **foundational data layer** for the Aegis-9 multi-agent orchestration system. It provides realistic, version-controlled datasets that power demo workflows, backend APIs, multi-agent decision logic, and explainable AI (XAI) features. Each file has been designed using OpenAPI 3.0.3 standards for schemas, types, and validation. All entries provide realistic, operations-grade field and incident data.

This detailed README serves as the definitive guide for:

- **Purpose** of each dataset
- **Agent integration** and operational role
- **Schema/compliance notes**
- **Best practices and maintenance**

### Why Is This Folder Critical?

1. **Demo credibility** – Enables believable agent interactions with realistic, multi-dimensional scenarios.
2. **Backend enablement** – Serves as the data backbone; every REST API draws from these files for logic.
3. **Development agility** – Allows rapid iteration and testing without the need for a live database.
4. **Judging readiness** – Makes testing, walkthroughs, and offline demos possible, even under network constraints.
5. **Audit and XAI** – All data is structured for explainability, traceability, and regulatory compliance.

---

## File-by-File Reference

### 1. `crews.json` — Field Crew Roster and Availability

**Role:** Primary dataset enabling the Scheduler Agent to assign jobs, check certifications, compliance, location awareness, shift calendars, fatigue tracking, and equipment allocation.

- **Schema:** [OpenAPI 3.0.3] All crew objects, members, equipment, vehicles, performance, shift, and rest compliance fields.
- **Usage:**
  - Crew lookup and assignment matching for Scheduler Agent
  - Tool for Orchestrator and Governance Agents to validate resource span of control, rest period compliance (APPA/OSHA guidance), and on-call status
  - Real-time status for dispatching via backend API (`crews.json` → `/api/v1/crews`)
- **Features:**
  - 10 full crew entries; Chief/member distinctions; all safety certifications and experiential metadata
  - Location, contact, and vehicle details for end-to-end scheduling and traceability
  - Track workload, fatigue, incident-free records, and SLA/QoS compliance metrics

### 2. `historical_incidents.json` — Risk Intelligence and Pattern Matching

**Role:** Historical archive for Sentinel Agent's XAI-driven pattern triage and Governor Agent's explainability logic.

- **Schema:** [OpenAPI 3.0.3] Nested infrastructure, weather, metrics, SOP compliance, causal and outcome fields
- **Usage:**
  - Supports incident classification by matching live alerts to past precedents (risk scoring and triage)
  - Supplies context for explainable AI by surfacing historical analogs (“92% similar to HIST-2023-0142”)
  - Enables continuous improvement feedback loop (lessons learned tracked)
- **Features:**
  - Equipment failures, outages, cascading failures, weather-driven events, and major maintenance cases
  - All fields needed for FEMA/NERC regulatory analysis and audit
  - Response outcomes, follow-up, lessons-learned, cost, and media coverage tracking

### 3. `incidents_sample.json` — Live or Simulated Incident Feed

**Role:** Primary input for Orchestrator Agent alert ingestion, Sentinel triage, and multi-agent workflow execution during demos.

- **Schema:** [OpenAPI 3.0.3] Rich incident metadata: type, status, alert source, environmental and sensor readings, assignment, XAI and approval structures.
- **Usage:**
  - Provides initial trigger for end-to-end demo (e.g. transformer thermal hotspot)
  - Enables stepwise agent workflows: Triage → Approval → Planning → Scheduling/Dispatch → Resolution
  - Every field crafted to facilitate bot-human interaction, action dashboards, and audit trails
- **Features:**
  - Realistic multi-state incident status (New, TriageInProgress, InProgress, Resolved, Closed)
  - Cross-references work orders, crew assignments, XAI approval records
  - Captures all data needed to match historical precedents and SOPs

### 4. `inventory.json` — Equipment, Parts, Materials, and Safety Inventory

**Role:** Data source for Supply Agent's 3-tier resource fulfillment (check stock, procure from vendors, suggest alternatives); key for Planner work order validation and Scheduler equipment allocation.

- **Schema:** [OpenAPI 3.0.3] Inventory and storage schemas, reservations, specs, maintenance, vendor cross-links
- **Usage:**
  - Supplies real-time stock, compliance, and reservation status for all operational needs
  - Enables tiered fulfillment (immediate, on-order, procure) and regulatory cost traceability (FEMA PDAT, UNHCR ABC/XYZ controls)
  - Coordinates with vendor catalog for automated emergency procurement
- **Features:**
  - 20+ items: transformers, breakers, PPE, cables, oil, safety kits, test instruments
  - Lifecycle, depreciation, compatibility, and condition tracking
  - Reservation and location fields for field readiness and logistics

### 5. `vendor_catalog.json` — Emergency Vendor/Mutual Aid Marketplace

**Role:** Tier 2 procurement directory when `inventory.json` cannot fulfill demand; backbone for rapid mobilization, cost control, and FEMA/EMAC-compliant mutual aid.

- **Schema:** [OpenAPI 3.0.3] Rich vendor/business, compliance, contract, and performance fields
- **Usage:**
  - Registry for Supply Agent to automate vendor selection/ranking by item, zone, performance
  - Reference for Governor/Auditor on cost, surge pricing, and FEMA documentation
  - Links mutual aid partners for cross-utility emergency resource sharing (EMAC/PDAT standards)
- **Features:**
  - Detailed contacts (emergency, after-hours, 24/7)
  - Delivery, rush, installation, and fulfillment guarantees
  - On-time rate, audit trail, dispute/issue tracking for explainable procurement decisions
  - Complete compliance certifications and contract management

---

## Integration Best Practices

- Always treat this folder as the **single source of truth** for agent and backend logic
- Preserve strict version control and backups
- All changes should be reviewed for structure compliance, XAI traceability, and regulatory readiness
- Keep this README updated with schema or field changes
- For hackathon judging: demonstrate how each agent (Scheduler, Sentinel, Planner, Supply, Governor/Auditor) draws on these datasets in real time

## Extensions & Customization

- Easily extensible for new agents, additional incident types, expanded inventory, or new vendors by following the schema templates
- Supports transition to a database layer post-hackathon by preserving OpenAPI schema congruence

## Contacts

- Data schema questions: dataops@aegis9.org
- Procurement/vendor: procurement@aegis9.org
- General operations: operations@aegis9.org

---

This README lays the groundwork for operational excellence, multi-agent orchestration, and the rigor required for enterprise-grade, explainable disaster response demos. Every field and relationship in these files is justified for real-world operational, audit, and innovation value. Welcome to the Aegis-9 data core!
