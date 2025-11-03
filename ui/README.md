# AEGIS-9 NeuroGlass Command Console

![AEGIS-9](https://img.shields.io/badge/AEGIS--9-v1.0.0-blue)
![IBM watsonx](https://img.shields.io/badge/IBM-watsonx-blue)
![React](https://img.shields.io/badge/React-18.3-61dafb)
![TypeScript](https://img.shields.io/badge/TypeScript-5.x-3178c6)

**Next-Generation Disaster Response Coordination System**

AEGIS-9 is an AI-powered command console that revolutionizes disaster response through intelligent multi-agent orchestration. Built for the IBM watsonx Hackathon, it demonstrates how explainable AI can save lives during critical emergencies.

## 🚀 Features

### 7 Specialized AI Agents

- **Orchestrator**: Central coordinator for incident detection and task delegation
- **Sentinel**: Risk assessment and incident triage
- **Governor**: Explainable AI decision-making with compliance validation
- **Planner**: Work order generation and documentation management
- **Scheduler**: Crew coordination and resource allocation
- **Supply**: Inventory management and procurement optimization
- **Auditor**: Immutable audit trails and compliance reporting

### Core Capabilities

- 🎯 Real-time incident monitoring and triage
- 🤖 Multi-agent AI workflow orchestration
- 📊 Live KPI dashboards and analytics
- 🗺️ Interactive agent network visualization
- 🔊 ElevenLabs voice synthesis integration
- 📱 Responsive dark glass aesthetic UI
- ⚡ Socket.IO real-time updates
- 📋 Explainable AI approval system

## 🛠️ Technology Stack

**Frontend:**

- React 18 + TypeScript
- Tailwind CSS with custom NeuroGlass theme
- Framer Motion for animations
- D3.js for network visualization
- Chart.js for data visualization
- Socket.IO client for real-time communication

**Backend (Flask - Not Included):**

- Flask + Flask-SocketIO
- SQLAlchemy ORM
- IBM watsonx Orchestrate integration
- ElevenLabs Voice AI
- Redis for caching
- SQLite/PostgreSQL database

## 📦 Installation

### Prerequisites

- Node.js 18+ and npm
- Python 3.9+ (for backend)
- IBM Cloud account (for watsonx)
- ElevenLabs API key (optional)

### Frontend Setup

```bash
# Clone the repository
git clone <your-repo-url>
cd aegis9-console

# Install dependencies
npm install

# Copy environment variables
cp .env.example .env.local

# Start development server
npm run dev
```

### Environment Configuration

Edit `.env.local` with your configuration:

```env
VITE_BACKEND_URL=http://localhost:5000
IBM_CLOUD_API_KEY=your_ibm_api_key
WATSONX_ORCHESTRATE_URL=your_watsonx_url
ELEVENLABS_API_KEY=your_elevenlabs_key
```

## 🎨 Design System

AEGIS-9 uses a custom **NeuroGlass** design system:

- **Background**: Radial ocean blue gradient
- **Primary**: IBM Blue (#0F62FE)
- **Accent**: Cyan (#26E39F)
- **Alert**: Red (#FF4C4C)
- **Glass Panels**: Backdrop blur with subtle borders
- **Fonts**: Orbitron (headers) + IBM Plex Sans (body)

## 📱 Pages

1. **Dashboard** (`/`) - Mission control with KPIs and agent status
2. **Incident Hub** (`/incidents`) - Central incident directory
3. **Create Incident** (`/incident/create`) - New incident form
4. **Incident Decision** (`/incident/decision/:id`) - AI workflow visualization
5. **Incident Detail** (`/incident/:id`) - Full incident lifecycle
6. **Approval Card** (`/incident/:id/approval`) - Governor AI decisions
7. **Agent Network** (`/agents`) - Interactive D3 network graph
8. **About** (`/about`) - Project information and credits

## 🔌 API Integration

### Backend Endpoints (To Implement)

``` bash

# Incidents
GET    /api/v1/incidents
POST   /api/v1/incidents
GET    /api/v1/incidents/:id

# Agents
GET    /api/v1/agents/status
GET    /api/v1/agents/network

# Tasks & Scheduling
POST   /api/v1/tasks
GET    /api/v1/calendar/crews/available

# Inventory
GET    /api/v1/inventory/search
POST   /api/v1/inventory/reserve

# Audit & Compliance
POST   /api/v1/audit/log
GET    /api/v1/audit/report/:id

# Knowledge Base
GET    /api/v1/knowledge/search

# Voice AI
POST   /api/v1/voice/synthesize

# System
GET    /api/v1/health
GET    /api/v1/metrics
```

### Socket.IO Events

**Emit:**

- `subscribe_metrics`
- `subscribe_incident`
- `agent_status_request`

**Receive:**

- `incident_update`
- `agent_status`
- `metrics_update`
- `approval_request`
- `agent_response`

## 🎯 Roadmap

### Phase 1 (Current)

- ✅ Frontend architecture
- ✅ 8 foundational pages
- ✅ Design system
- ✅ Real-time scaffolding
- ⏳ Backend integration

### Phase 2 (Planned)

- [ ] Flask backend implementation
- [ ] IBM watsonx agent integration
- [ ] ElevenLabs voice synthesis
- [ ] Database schema and migrations
- [ ] Authentication system

### Phase 3 (Future)

- [ ] Mobile app (React Native)
- [ ] Advanced analytics
- [ ] ML-powered predictions
- [ ] Multi-tenant support

## 👨‍💻 Creator

**Mohd Faraz**

- Built for IBM watsonx Hackathon 2025
- [GitHub](https://github.com/mohdfaraz)
- [LinkedIn](https://linkedin.com/in/mohdfaraz)
- [Medium](https://medium.com/@mohdfaraz)

## 📄 License

MIT License - See LICENSE file for details

## 🙏 Acknowledgments

- IBM watsonx Orchestrate team
- ElevenLabs for voice AI
- Shadcn/ui for component library
- Lovable for development platform

---

Built with ❤️ for saving lives during disasters
