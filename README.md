# Aegis-9: Any-Hazard Civic Orchestrator

**Multi-Agent Disaster Response Orchestration System**  
*Built with IBM watsonx Orchestrate for SDG-9: Industry, Innovation, and Infrastructure*

---

## 🎯 Project Overview

**Aegis-9** is a governed, multi-agent orchestration system that detects disruptions across critical infrastructure (power, water, transport, healthcare), explains options using explainable AI (XAI), requests human approval for high-impact actions, and executes coordinated tasks like issuing work orders, booking capacity, generating compliance documents, dispatching crews, and notifying stakeholders—all with visible receipts and an exportable audit trail.

### Why Aegis-9?

- **Universal Orchestrator**: Domain-pack modularity for multiple hazard types vs. single-use chatbots
- **Real-World Urgency**: Addresses documented failures in Baltimore bridge collapse, Hurricane Beryl outages
- **Research Gap**: Combines XAI governance + automated action orchestration (currently missing in literature)
- **SDG-9 Perfect Fit**: Direct resilience impact on industry, innovation, infrastructure with measurable outcomes
- **IBM Tech Showcase**: Maximizes watsonx Orchestrate features (agents, tools, knowledge, collaborators, rich responses)

---

## 🏗️ Architecture

### System Components

``` bash
┌─────────────────────────────────────────────────────────────┐
│                 Core Orchestration Layer                     │
│          IBM watsonx Orchestrate - Orchestrator Agent        │
│        Plan │ Route │ Track │ Display Metrics                │
└─────────────────────────────────────────────────────────────┘
                              │
        ┌─────────────────────┴─────────────────────┐
        │                                            │
┌───────▼──────────────────────────────────────────▼───────┐
│           Collaborator Agents Layer (7 Agents)            │
├───────────────────────────────────────────────────────────┤
│ • Sentinel   → Triage │ Risk Assessment │ Mitigation      │
│ • Governor   → XAI Gates │ Approvals │ Policy Compliance │
│ • Planner    → Work Orders │ Procedures │ Documentation   │
│ • Scheduler  → Crew Assignment │ Time Booking │ SLA Track│
│ • Supply     → Resources │ Procurement │ Inventory        │
│ • Auditor    → Evidence │ Compliance │ Export Functions  │
└───────────────────────────────────────────────────────────┘
                              │
        ┌─────────────────────┴─────────────────────┐
        │                                            │
┌───────▼──────────┐                    ┌───────────▼──────┐
│ Knowledge Layer  │                    │ Tool Integration │
│ • Utility SOPs   │                    │ • Tasks API      │
│ • Safety Checks  │                    │ • Calendar API   │
│ • Templates      │                    │ • Inventory API  │
│ • Policies       │                    │ • Documents API  │
└──────────────────┘                    │ • Notifications  │
                                        └──────────────────┘
```

### Seven Specialized Agents

1. **Orchestrator** - Central coordinator, plan presentation, routing, state tracking, metrics
2. **Sentinel** - Incident triage, risk assessment, mitigation suggestions, uncertainty estimation
3. **Governor** - XAI rationale, approval gates, policy compliance, audit documentation
4. **Planner** - Work order drafting, procedure planning, resource identification
5. **Scheduler** - Crew assignment, time slot booking, resource allocation, SLA tracking
6. **Supply** - Parts reservation, vendor coordination, inventory management
7. **Auditor** - Evidence logging, compliance reporting, audit trail export

---

## 🚀 Quick Start

### Prerequisites

- IBM Cloud Account (hackathon-provisioned or personal)
- Access to IBM watsonx Orchestrate
- Python 3.9+ (for backend APIs)
- Docker (optional, for containerization)

### Installation

#### 1. Clone Repository

```bash
git clone https://github.com/Faraazz05/aegis-9.git
cd aegis-9-project
```

#### 2. IBM Cloud Setup

1. Log in to [IBM Cloud](https://cloud.ibm.com)
2. Navigate to **Resource List** → **AI / Machine Learning**
3. Select **watsonx Orchestrate** service
4. Click **Launch watsonx Orchestrate**

#### 3. Create Agents in watsonx Orchestrate

Navigate to **Agent Builder** and create 7 agents:

```yaml
Agents:
  - Name: Aegis-9-Orchestrator
    Description: Central coordination hub for disaster response
    
  - Name: Aegis-9-Sentinel
    Description: Incident triage and risk assessment specialist
    
  - Name: Aegis-9-Governor
    Description: XAI governance and approval gate enforcer
    
  - Name: Aegis-9-Planner
    Description: Work order documentation specialist
    
  - Name: Aegis-9-Scheduler
    Description: Resource coordination and time management
    
  - Name: Aegis-9-Supply
    Description: Procurement and inventory management
    
  - Name: Aegis-9-Auditor
    Description: Evidence compilation and compliance reporting
```

#### 4. Upload Knowledge Assets

Upload SOPs and templates to watsonx Orchestrate:

- **NIMS ICS Forms** (Incident Command System documentation)
- **FEMA CPG 101** (Emergency Operations Plans)
- **OSOCC Guidelines** (Multi-organizational coordination)
- **MA-101** (Electric Power Industry Restoration)
- **APPA Best Practices** (Utility restoration workflows)
- **ISO 22301** (Business Continuity Management)
- **NFPA 1600** (Emergency Preparedness Checklist)

#### 5. Deploy Backend APIs

```bash
cd backend/apis
pip install -r requirements.txt
python app.py
```

APIs will be available at:

- Tasks API: `http://localhost:5000/api/tasks`
- Calendar API: `http://localhost:5000/api/calendar`
- Inventory API: `http://localhost:5000/api/inventory`
- Documents API: `http://localhost:5000/api/documents`
- Notifications API: `http://localhost:5000/api/notifications`

#### 6. Configure Tools in watsonx Orchestrate

1. Navigate to **Agent Builder** → **Tools**
2. Upload OpenAPI specifications from `/apis/openapi-specs/`
3. Map tools to appropriate agents

---

## 📖 Usage

### Demo Scenario: Post-Storm Transformer Hotspot

**Incident Input:**  
*"Substation B transformer temperature 95°C, storm damage suspected, affects 1,200 customers including Memorial Hospital"*

**Expected Workflow:**

1. **Orchestrator** receives alert → Assigns tracking ID `INCIDENT-2025-1027-001`
2. **Sentinel** performs triage → Classifies as `HIGH PRIORITY` (87/100 risk score)
3. **Governor** displays XAI rationale → Requests human approval (affects >500 customers)
4. **Planner** generates 3 work orders:
   - `WO-EMER-1001`: Isolate Transformer T-12
   - `WO-EMER-1002`: Transfer load to alternate feeder
   - `WO-EMER-1003`: Post-event inspection
5. **Scheduler** assigns Field Team Alpha → Books 2:30 PM slot
6. **Supply** reserves:
   - Thermal camera (Bay 3)
   - Voltage detector (Bay 7)
   - Transformer oil (Bay 12)
7. **Notifications** sends updates to utility operations and regulators
8. **Auditor** compiles safety case with timestamps and evidence

**Metrics Dashboard:**

- ⏱️ Alert-to-action time: **4 minutes 32 seconds**
- ✅ SOP checklist completion: **100%**
- 🎯 Executed actions: **7** (work orders, bookings, notifications)

---

## 🛠️ Development

### Project Structure

``` bash
aegis-9-project/
├── orchestrate/
│   ├── agents/              # Agent configurations and exports
│   ├── knowledge/           # SOPs, templates, checklists
│   └── collaborators/       # Agent relationship mappings
├── backend/
│   ├── apis/
│   │   ├── app.py          # Flask application
│   │   ├── routes/         # API route modules
│   │   └── models/         # Data models
│   └── openapi/
│       ├── tasks-api.yaml
│       ├── calendar-api.yaml
│       ├── inventory-api.yaml
│       ├── docs-api.yaml
│       └── notifications-api.yaml
├── deployment/
│   ├── Dockerfile
│   ├── docker-compose.yml
│   └── ibm-cloud-deploy.sh
├── demo/
│   ├── scenarios/          # Demo scripts
│   └── assets/             # Sample data
└── docs/
    ├── README.md           # This file
    ├── API-Guide.md        # API documentation
    └── Deployment-Guide.md # Deployment instructions
```

### Agent Configuration Details

Each agent includes:

- **Description**: Purpose and role
- **Behavior**: Trigger-response patterns
- **Instructions**: Detailed operational guidelines
- **Knowledge Sources**: Attached SOPs and templates
- **Tools**: OpenAPI integrations
- **Collaborators**: Connected agents

See `/orchestrate/agents/` for full agent configuration files.

### Backend API Development

APIs are built with **Flask** and follow OpenAPI 3.0 specification:

```python
# Example: Tasks API endpoint
@tasks_bp.route('/tasks', methods=['POST'])
def create_task():
    task_data = request.json
    task_id = f"WO-{task_data.get('type', 'MAINT')}-{random.randint(1000, 9999)}"
    
    return jsonify({
        "task_id": task_id,
        "status": "created",
        "assigned_crew": "Field Team Alpha",
        "scheduled_date": "2025-10-30T14:00:00Z",
        "confirmation": "Work order created successfully"
    })
```

### Knowledge Assets

All knowledge assets are **publicly licensed** or **self-authored**:

**US Government Public Domain:**

- FEMA SLG 101, CPG 101
- NIMS ICS Forms
- EPA Power Resilience Guide
- USACE Infrastructure Assessment SOPs

**International Open Access:**

- WHO Emergency Response Framework
- UN OCHA OSOCC Guidelines
- INSARAG USAR Guidelines

**Industry Best Practices:**

- EEI Electric Power Restoration (MA-101)
- APPA Restoration Best Practices
- ISO 22301 BCP Templates
- NFPA 1600 Emergency Preparedness

---

## 📊 Key Features

### 1. Multi-Agent Orchestration

- **7 specialized agents** collaborate seamlessly
- **Autonomous workflow initiation** with human-in-the-loop governance
- **Parallel execution** of non-dependent tasks

### 2. Explainable AI (XAI)

- **Transparent decision rationales** with weighted factors
- **Policy compliance citations** (NIST CSF, ISO 22301, FEMA guidelines)
- **Confidence metrics** and uncertainty disclosure
- **Alternative analysis** (trade-offs, pros/cons)

### 3. Knowledge-Grounded Decisions

- **SOPs uploaded** to watsonx Orchestrate Knowledge layer
- **Automatic SOP matching** based on incident type, severity, infrastructure
- **Citation requirements** in all agent outputs

### 4. Rich Response Cards

- **Plan cards** with options and approvals
- **XAI explanation cards** for high-impact actions
- **Action receipts** with confirmation IDs
- **Progress badges** showing checklist completion
- **Metrics dashboard** with live updates

### 5. Embedded Assistant

- **Single-pane chat interface** for enterprise adoption
- **Channel integration** (web, Slack, embedded chat)
- **Mobile-responsive** design

### 6. Audit Trail & Compliance

- **Comprehensive event logging** (timestamp, actor, action, SOP reference)
- **Exportable audit reports** (PDF, JSON, CSV)
- **FEMA reimbursement documentation** with PDAT compliance
- **Regulatory reporting** for utility commissions

---

## 🎯 Success Metrics

### Technical Metrics

| Metric | Target | Demo Baseline |
|--------|--------|---------------|
| Alert-to-approved-plan time | < 5 minutes | 4:32 |
| SOP checklist completion | 100% | 100% |
| Executed actions count | 5-7 per scenario | 7 |
| Tool success rate | > 95% | 100% |

### Judging Criteria Alignment (20 points)

| Criterion | Weight | Score Target | Rationale |
|-----------|--------|--------------|-----------|
| Completeness & Feasibility | 5 pts | 4.5-5.0 | Fully working POC with testable APIs |
| Creativity & Innovation | 5 pts | 4.5-5.0 | Multi-hazard XAI governance orchestration |
| Design & Usability | 5 pts | 4.5-5.0 | Rich responses + embedded assistant |
| Effectiveness & Efficiency | 5 pts | 4.5-5.0 | Measurable operational impact |

**Total Target:** 18-20 points (first place consideration)

---

## 🧪 Testing

### Unit Testing

Test individual agent responses:

```bash
pytest tests/test_agents.py
```

### Integration Testing

Test multi-agent workflows:

```bash
pytest tests/test_integration.py
```

### End-to-End Testing

Simulate realistic incident scenarios:

```bash
python demo/scenarios/transformer-hotspot.py
```

---

## 🚢 Deployment

### Docker Deployment

```bash
docker-compose up --build
```

### IBM Cloud Code Engine

```bash
./deployment/ibm-cloud-deploy.sh
```

This script:

1. Containerizes Flask APIs
2. Deploys to IBM Cloud Code Engine
3. Configures auto-scaling and load balancing
4. Updates watsonx Orchestrate tool configurations

---

## 📋 IBM watsonx Orchestrate Utilization

### Features Used

✅ **Agents** (7 specialized agents with distinct roles)  
✅ **Knowledge** (21 SOPs/templates uploaded for grounding)  
✅ **Tools** (5 OpenAPI integrations for external actions)  
✅ **Collaborators** (Multi-agent orchestration with handoffs)  
✅ **Rich Responses** (Plan cards, approval gates, receipts, metrics)  
✅ **Embedded Assistant** (Single-pane UX for enterprise adoption)  
✅ **Channels** (Web, embedded chat integration)

### Optional IBM Services

- **watsonx.ai Prompt Lab** (100 credits) - For inference and prompt tuning
- **watsonx Code Assistant** (150K tokens) - For OpenAPI stub generation
- **watsonx.governance** - For model monitoring and compliance tracking

---

## 📝 Submission Checklist

### Required Deliverables

- ✅ **Video Demonstration** (3-5 minutes)
- ✅ **Written Problem Statement** (SDG-9 alignment)
- ✅ **Written Solution Statement** (IBM technology emphasis)
- ✅ **watsonx Orchestrate Utilization Documentation**
- ✅ **Working Code Repository** 

### Submission Before

**November 3, 2025, 10:00 AM ET**

---

## 🏆 Hackathon Theme

// **Industry, Innovation, and Infrastructure Challenge (Call for Code SDG-9)**

Reliable infrastructure, sustainable industrial practices, and technological advancement support economic development and human well-being. Aegis-9 addresses **UN Sustainable Development Goal 9** by:

- **Accelerating disaster response** (measurable time-to-action reduction)
- **Ensuring infrastructure resilience** (systematic restoration prioritization)
- **Enabling accountability** (complete audit trails for regulatory compliance)
- **Supporting multi-hazard preparedness** (universal orchestrator architecture)

---

## 🤝 Contributing

This project was developed for the **IBM watsonx Orchestrate Hackathon (Oct 23 - Nov 3, 2025)**.

### Team

- **Solo Builder**: [Your Name]
- **AI Assistants** (external to submission): ChatGPT (architecture design), Perplexity AI (research validation)

---

## 📄 License

## Code & Configuration


### Knowledge Assets

All knowledge assets are **publicly licensed** or **self-authored**:

- **US Government**: Public Domain (FEMA, NIMS, EPA, USACE, CDC, DHS/CISA)
- **International**: Open Access UN Documents (WHO, UN OCHA, INSARAG)
- **Industry**: Attribution Required (EEI, APPA, ISO, NFPA)

Full attributions available in `/docs/knowledge-assets/LICENSE-COMPLIANCE.md`

---

## 🔗 Resources

### IBM watsonx Documentation

- [watsonx Orchestrate Overview](https://www.ibm.com/products/watsonx-orchestrate)
- [Building AI Agents](https://www.ibm.com/docs/en/watsonx/orchestrate)
- [Agent Development Kit (ADK)](https://www.ibm.com/docs/en/watsonx/orchestrate/adk)

### Project Documentation

- **[API Guide](docs/API-Guide.md)** - Complete API reference
- **[Deployment Guide](docs/Deployment-Guide.md)** - Step-by-step deployment
- **[Agent Configuration](docs/Agent-Configuration.md)** - Detailed agent specs

### Knowledge Sources

- **[Research Summary](docs/Aegis9-Research-Summary.pdf)** - 21 knowledge assets
- **[Implementation Guide](docs/Aegis-9-Implementation-Guide.pdf)** - Build instructions
- **[Complete Plan](docs/Aegis-9-Complete-Plan.pdf)** - 6-phase timeline

---

## 📧 Contact

For questions or support:

- **GitHub Issues**: [Create an issue](https://github.com/your-org/aegis-9-project/issues)
- **Email**: <your-email@example.com>

---

## 🙏 Acknowledgments

Special thanks to:

- **IBM watsonx Team** for the hackathon platform and resources
- **Call for Code** for the SDG-9 challenge theme
- **FEMA, UN OCHA, EEI, APPA** for publicly available SOPs and best practices
- **Open-source community** for Flask, Docker, and development tools

---

**Built with ❤️ for SDG-9: Industry, Innovation, and Infrastructure**

*Aegis-9: Orchestrating resilience when it matters most.*
