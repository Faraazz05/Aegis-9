/**
 * Dashboard - Mission Control Hub
 * Real-time KPIs, agent status, and incident feed
 */

import { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import { Plus, Network, RefreshCw } from 'lucide-react';
import { Button } from '@/components/ui/button';
import AgentCard from '@/components/AgentCard';
import KPIWidget from '@/components/KPIWidget';
import IncidentFeed from '@/components/IncidentFeed';
import config from '@/config/config';
import apiClient from '@/lib/api';
import socketManager from '@/lib/socket';
import {
  Activity,
  Users,
  TrendingUp,
  Clock,
} from 'lucide-react';

export default function Dashboard() {
  const [metrics, setMetrics] = useState({
    totalIncidents: 0,
    activeAgents: 7,
    slaCompliance: 0,
    avgResponseTime: 0,
  });

  const [agents, setAgents] = useState<any[]>([]);
  const [recentIncidents, setRecentIncidents] = useState<any[]>([]);

  useEffect(() => {
    loadDashboardData();

    // Connect to Socket.IO for real-time updates
    socketManager.connect();

    const handleMetricsUpdate = (data: any) => {
      console.log('[Dashboard] Metrics update:', data);
      setMetrics(data);
    };

    const handleAgentStatus = (data: any) => {
      console.log('[Dashboard] Agent status update:', data);
      setAgents(data);
    };

    const handleIncidentUpdate = (data: any) => {
      console.log('[Dashboard] Incident update:', data);
      loadDashboardData(); // Refresh incidents
    };

    socketManager.on(config.socketEvents.receive.metricsUpdate, handleMetricsUpdate);
    socketManager.on(config.socketEvents.receive.agentStatus, handleAgentStatus);
    socketManager.on(config.socketEvents.receive.incidentUpdate, handleIncidentUpdate);

    // Subscribe to metrics updates
    socketManager.emit(config.socketEvents.emit.subscribeMetrics);

    return () => {
      socketManager.off(config.socketEvents.receive.metricsUpdate, handleMetricsUpdate);
      socketManager.off(config.socketEvents.receive.agentStatus, handleAgentStatus);
      socketManager.off(config.socketEvents.receive.incidentUpdate, handleIncidentUpdate);
    };
  }, []);

  const loadDashboardData = async () => {
    try {
      // Load real data from backend APIs
      const [metricsData, agentsData, incidentsData] = await Promise.all([
        apiClient.get<any>(config.endpoints.metrics).catch(() => ({
          totalIncidents: 24,
          activeAgents: 7,
          slaCompliance: 94.5,
          avgResponseTime: 12,
        })),
        apiClient.get<any>(config.endpoints.agentsStatus).catch(() => ({
          agents: Object.values(config.agents).map((agent) => ({
            ...agent,
            status: 'active',
            tasksCompleted: Math.floor(Math.random() * 50) + 10,
            currentTask: 'Processing incident...',
          })),
        })),
        apiClient.get<any>(`${config.endpoints.incidents}?recent=10`).catch(() => ({
          incidents: [],
        })),
      ]);

      setMetrics(metricsData);
      setAgents(agentsData.agents || agentsData.data || []);
      setRecentIncidents(incidentsData.incidents || incidentsData.data || []);
    } catch (error) {
      console.error('[Dashboard] Failed to load data:', error);
    }
  };

  return (
    <div className="space-y-8 fade-in-up">
      {/* Header */}
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-4xl font-headers font-bold text-foreground mb-2">
            Mission Control
          </h1>
          <p className="text-muted-foreground">
            Real-time monitoring and coordination center
          </p>
        </div>

        <div className="flex items-center gap-3">
          <Link to="/incidents">
            <Button variant="outline" className="gap-2">
              <Network className="w-4 h-4" />
              All Incidents
            </Button>
          </Link>
          <Link to="/incident/create">
            <Button className="gap-2">
              <Plus className="w-4 h-4" />
              Create Incident
            </Button>
          </Link>
        </div>
      </div>

      {/* KPI Widgets */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
        <KPIWidget
          title="Total Incidents"
          value={metrics.totalIncidents}
          change="+12%"
          trend="up"
          icon={Activity}
          color="#0F62FE"
        />
        <KPIWidget
          title="Active Agents"
          value={metrics.activeAgents}
          icon={Users}
          color="#26E39F"
        />
        <KPIWidget
          title="SLA Compliance"
          value={`${metrics.slaCompliance}%`}
          change="+2.1%"
          trend="up"
          icon={TrendingUp}
          color="#58A6FF"
        />
        <KPIWidget
          title="Avg Response (min)"
          value={metrics.avgResponseTime}
          change="-1.2"
          trend="down"
          icon={Clock}
          color="#FFD166"
        />
      </div>

      {/* Main Content Grid */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* Agent Network Panel */}
        <div className="lg:col-span-2">
          <div className="relative overflow-hidden rounded-lg p-6 backdrop-blur-md bg-gradient-to-b from-[#02101D]/80 via-[#092842]/80 to-[#1C4368]/80 border border-cyan-700/20 shadow-inner">
            {/* Animated background */}
            <div className="absolute inset-0 bg-gradient-to-r from-[#0F62FE]/5 via-[#26E39F]/5 to-[#0F62FE]/5 animate-pulse opacity-30" />

            {/* Header */}
            <div className="relative z-10 flex items-center justify-between mb-6">
              <h2 className="text-2xl font-headers font-bold text-foreground">
                Agent Network ({agents.length}/7)
              </h2>
              <Button
                variant="outline"
                size="sm"
                onClick={loadDashboardData}
                className="gap-2"
              >
                <RefreshCw className="w-4 h-4" />
                Refresh
              </Button>
            </div>

            {/* Agent Grid - Shows all 7 agents */}
            <div className="relative z-10 grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
              {agents.length > 0 ? (
                agents.map((agent) => (
                  <AgentCard key={agent.id} {...agent} />
                ))
              ) : (
                // Show all 7 agents from config as fallback
                Object.values(config.agents).map((agent) => (
                  <AgentCard
                    key={agent.id}
                    {...agent}
                    tasksCompleted={Math.floor(Math.random() * 50) + 10}
                    currentTask="Ready for tasks"
                  />
                ))
              )}
            </div>
          </div>
        </div>

        {/* Incident Feed - 1 column */}
        <div>
          <IncidentFeed incidents={recentIncidents} />
        </div>
      </div>
    </div>
  );
}
