/**
 * Incident Decision - AI Agent Workflow
 * Sequential AI agent reasoning and decision flow
 */

import { useEffect, useState } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import { motion, AnimatePresence } from 'framer-motion';
import { Button } from '@/components/ui/button';
import { CheckCircle, Clock, Loader2, Download } from 'lucide-react';
import config from '@/config/config';
import apiClient from '@/lib/api';
import socketManager from '@/lib/socket';

interface AgentResponse {
  agentId: string;
  agentName: string;
  status: 'pending' | 'processing' | 'complete';
  response?: string;
  confidence?: number;
  sopReference?: string;
  timestamp?: string;
}

export default function IncidentDecision() {
  const { id } = useParams();
  const navigate = useNavigate();
  const [agentResponses, setAgentResponses] = useState<AgentResponse[]>([]);

  useEffect(() => {
    initializeWorkflow();

    socketManager.on(
      config.socketEvents.receive.agentResponse,
      handleAgentResponse
    );

    return () => {
      socketManager.off(
        config.socketEvents.receive.agentResponse,
        handleAgentResponse
      );
    };
  }, [id]);

  const initializeWorkflow = async () => {
    try {
      await apiClient.get(config.endpoints.incidentWorkflow(id!));

      const agents = Object.values(config.agents);
      setAgentResponses(
        agents.map((agent, index) => ({
          agentId: agent.id,
          agentName: agent.name,
          status: index === 0 ? 'processing' : 'pending',
        }))
      );
    } catch (error) {
      console.error('[IncidentDecision] Failed to initialize workflow:', error);
    }
  };

  const handleAgentResponse = (data: {
    agentId: string;
    response: string;
    confidence: number;
    sopReference: string;
    timestamp: string;
  }) => {
    setAgentResponses((prev) =>
      prev.map((agent, index) => {
        if (agent.agentId === data.agentId) {
          return {
            ...agent,
            status: 'complete',
            response: data.response,
            confidence: data.confidence,
            sopReference: data.sopReference,
            timestamp: data.timestamp,
          };
        }

        // Move next agent to processing if previous just completed
        if (
          agent.status === 'pending' &&
          index > 0 &&
          prev[index - 1].agentId === data.agentId
        ) {
          return { ...agent, status: 'processing' };
        }

        return agent;
      })
    );
  };

  const handleApprove = () => {
    navigate(`/incident/${id}/approval`);
  };

  const handleReject = () => {
    navigate(`/incidents`);
  };

  const allComplete = agentResponses.every((r) => r.status === 'complete');

  const progressPercent = Math.round(
  (agentResponses.filter((r) => r.status === 'complete').length / agentResponses.length) * 100
  );

  const handleExportPDF = () => {
  const element = document.getElementById('incident-report');
  if (!element) return;

  import('html2pdf.js').then((html2pdf) => {
    html2pdf.default()
      .set({ margin: 0.5, filename: `incident-${id}-report.pdf`, html2canvas: { scale: 2 } })
      .from(element)
      .save();
  });
};

return (
  <div className="max-w-5xl mx-auto space-y-6 fade-in-up">
    {/* Progress Bar */}
    <div className="space-y-2">
      <div className="w-full bg-secondary/30 rounded-full h-4 overflow-hidden">
        <div
          className="bg-primary h-full transition-all duration-500"
          style={{ width: `${progressPercent}%` }}
        />
      </div>
      <p className="text-sm text-muted-foreground text-right">
        {progressPercent}% complete
      </p>
    </div>

    {/* Report Content */}
    <div id="incident-report" className="space-y-6">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-4xl font-headers font-bold text-foreground mb-2">
            Incident Analysis
          </h1>
          <p className="text-muted-foreground">
            AI agents are analyzing the incident - Incident ID: {id}
          </p>
        </div>

        {allComplete && (
          <div className="flex items-center gap-2">
            <Button variant="outline" className="gap-2" onClick={handleExportPDF}>
              <Download className="w-4 h-4" />
              Export Report
            </Button>
          </div>
        )}
      </div>

      {/* Agent Flow */}
      <div className="space-y-4">
        <AnimatePresence mode="popLayout">
          {agentResponses.map((agent, index) => (
            <motion.div
              key={agent.agentId}
              initial={{ opacity: 0, y: 20 }}
              animate={{ opacity: 1, y: 0 }}
              exit={{ opacity: 0, y: -20 }}
              transition={{ delay: index * 0.1 }}
              className={`glass rounded-lg p-6 ${
                agent.status === 'processing' ? 'border-2 border-primary/50' : ''
              }`}
            >
              <div className="flex items-start gap-4">
                <div className="flex-shrink-0 mt-1">
                  {agent.status === 'pending' && (
                    <Clock className="w-6 h-6 text-muted-foreground" />
                  )}
                  {agent.status === 'processing' && (
                    <Loader2 className="w-6 h-6 text-primary animate-spin" />
                  )}
                  {agent.status === 'complete' && (
                    <CheckCircle className="w-6 h-6 text-accent" />
                  )}
                </div>

                <div className="flex-1">
                  <div className="flex items-center justify-between mb-2">
                    <h3 className="text-lg font-headers font-semibold text-foreground">
                      {agent.agentName}
                    </h3>
                    {agent.status === 'complete' && agent.confidence && (
                      <span className="text-sm font-semibold text-accent">
                        {agent.confidence.toFixed(1)}% confidence
                      </span>
                    )}
                  </div>

                  <p className="text-sm text-muted-foreground mb-3">
                    {config.agents[agent.agentId as keyof typeof config.agents]?.role || 'Agent Role'}
                  </p>

                  {agent.response && (
                    <div className="bg-secondary/30 rounded-lg p-4 mb-3">
                      <p className="text-sm text-foreground">{agent.response}</p>
                    </div>
                  )}

                  {agent.sopReference && (
                    <div className="flex items-center gap-2 text-xs text-muted-foreground">
                      <span>Reference: {agent.sopReference}</span>
                      {agent.timestamp && (
                        <>
                          <span>•</span>
                          <span>{agent.timestamp}</span>
                        </>
                      )}
                    </div>
                  )}

                  {/* Agent-Specific Actions */}
                  <div className="flex gap-2 mt-4">
                    <Button
                      variant="outline"
                      size="sm"
                      onClick={() => console.log(`Re-running ${agent.agentId}`)}
                    >
                      Re-run Agent
                    </Button>
                    <Button
                      variant="ghost"
                      size="sm"
                      onClick={() => console.log(`Viewing logs for ${agent.agentId}`)}
                    >
                      View Logs
                    </Button>
                  </div>
                </div>
              </div>
            </motion.div>
          ))}
        </AnimatePresence>
      </div>

      {/* Final Actions */}
      {allComplete && (
        <motion.div
          initial={{ opacity: 0 }}
          animate={{ opacity: 1 }}
          className="glass rounded-lg p-6 flex items-center justify-between"
        >
          <div>
            <h3 className="text-lg font-headers font-semibold text-foreground mb-1">
              All agents have completed their analysis
            </h3>
            <p className="text-sm text-muted-foreground">
              Review the recommendations and proceed to approval
            </p>
          </div>

          <div className="flex items-center gap-2">
            <Button variant="outline" onClick={handleReject}>
              Reject
            </Button>
            <Button onClick={handleApprove}>Proceed to Approval</Button>
          </div>
        </motion.div>
      )}
    </div>
  </div>
);
}