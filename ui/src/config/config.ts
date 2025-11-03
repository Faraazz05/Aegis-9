/**
 * Central Configuration
 * All API endpoints, agent definitions, and app constants
 */

const API_BASE_URL =
  import.meta.env.VITE_BACKEND_URL ||
  import.meta.env.VITE_API_BASE_URL ||
  'http://127.0.0.1:5000/api/v1';
const SOCKET_URL = import.meta.env.VITE_SOCKET_URL || 'http://localhost:3000';

export default {
  apiBaseUrl: API_BASE_URL,
  socketUrl: SOCKET_URL,

  // All 7 AI Agents
  agents: {
    RESPONDER: {
      id: 'RESPONDER',
      name: 'Responder Agent',
      role: 'Emergency response and coordination',
      status: 'active',
      icon: '🚨',
    },
    SCHEDULER: {
      id: 'SCHEDULER',
      name: 'Scheduler Agent',
      role: 'Crew allocation and time management',
      status: 'active',
      icon: '📅',
    },
    PLANNER: {
      id: 'PLANNER',
      name: 'Planner Agent',
      role: 'Work order and task management',
      status: 'active',
      icon: '📋',
    },
    SUPPLY: {
      id: 'SUPPLY',
      name: 'Supply Agent',
      role: 'Inventory and procurement',
      status: 'active',
      icon: '📦',
    },
    KNOWLEDGE: {
      id: 'KNOWLEDGE',
      name: 'Knowledge Agent',
      role: 'SOP search and documentation',
      status: 'active',
      icon: '📚',
    },
    GOVERNOR: {
      id: 'GOVERNOR',
      name: 'Governor Agent',
      role: 'Approval and compliance oversight',
      status: 'active',
      icon: '⚖️',
    },
    AUDITOR: {
      id: 'AUDITOR',
      name: 'Auditor Agent',
      role: 'Compliance tracking and evidence logging',
      status: 'active',
      icon: '🔍',
    },
  },

  // API Endpoints
  endpoints: {
    // Metrics & Dashboard
    metrics: `${API_BASE_URL}/metrics`,
    agentsStatus: `${API_BASE_URL}/agents/status`,

    // Incidents
    incidents: `${API_BASE_URL}/incidents`,
    incidentById: (id: string) => `${API_BASE_URL}/incidents/${id}`,
    incidentWorkflow: (id: string) => `${API_BASE_URL}/incidents/${id}/workflow`,
    incidentCrews: (id: string) => `${API_BASE_URL}/incidents/${id}/crews`,
    voiceIncident: (id: string) => `${API_BASE_URL}/incidents/${id}/voice`,

    // Knowledge Base
    knowledgeSearch: `${API_BASE_URL}/knowledge/search`,

    // Approval
    approvalById: (id: string) => `${API_BASE_URL}/approvals/${id}`,
    approvalDecide: (id: string) => `${API_BASE_URL}/approvals/${id}/decide`,

    // Audit
    auditLogs: `${API_BASE_URL}/audit/logs`,
    auditReport: (id: string) => `${API_BASE_URL}/audit/incidents/${id}`,
    auditExport: `${API_BASE_URL}/audit/export`,
    auditComplianceReport: `${API_BASE_URL}/audit/compliance`,

    // Scheduler & Crews
    crewsAvailable: `${API_BASE_URL}/crews/available`,
    langflowTravelTime: `${API_BASE_URL}/langflow/travel-time`,

    // Supply & Inventory
    inventorySearch: `${API_BASE_URL}/inventory/search`,
    inventoryReserve: `${API_BASE_URL}/inventory/reserve`,
    inventoryCostEstimate: `${API_BASE_URL}/inventory/cost-estimate`,

    // Planner & Tasks
    tasks: `${API_BASE_URL}/tasks`,
    taskById: (id: string) => `${API_BASE_URL}/tasks/${id}`,
  },

  // Socket.IO Events
  socketEvents: {
    emit: {
      subscribeMetrics: 'subscribe:metrics',
    },
    receive: {
      metricsUpdate: 'metrics:update',
      agentStatus: 'agent:status',
      agentResponse: 'agent:response',
      incidentUpdate: 'incident:update',
    },
  },
};

import config from '@/config/config';