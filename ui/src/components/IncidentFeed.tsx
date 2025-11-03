/**
 * Live Incident Feed Component
 * Real-time scrolling feed of recent incidents
 */

import { motion, AnimatePresence } from 'framer-motion';
import { AlertTriangle, Clock } from 'lucide-react';
import { Link } from 'react-router-dom';

interface Incident {
  id: string;
  title: string;
  severity: 'critical' | 'high' | 'medium' | 'low';
  status: string;
  timestamp: string;
}

interface IncidentFeedProps {
  incidents: Incident[];
  maxItems?: number;
}

export default function IncidentFeed({
  incidents,
  maxItems = 10,
}: IncidentFeedProps) {
  const severityConfig = {
    critical: {
      color: 'hsl(var(--destructive))',
      bg: 'bg-destructive/10',
      border: 'border-destructive/30',
      pulse: 'pulse-critical',
    },
    high: {
      color: 'hsl(var(--warning))',
      bg: 'bg-warning/10',
      border: 'border-warning/30',
      pulse: '',
    },
    medium: {
      color: 'hsl(var(--info))',
      bg: 'bg-info/10',
      border: 'border-info/30',
      pulse: '',
    },
    low: {
      color: 'hsl(var(--muted))',
      bg: 'bg-muted/10',
      border: 'border-muted/30',
      pulse: '',
    },
  };

  const displayedIncidents = incidents.slice(0, maxItems);

  return (
    <div className="glass rounded-lg p-6">
      <div className="flex items-center justify-between mb-4">
        <h3 className="text-lg font-headers font-semibold text-foreground">
          Live Incident Feed
        </h3>
        <Link
          to="/incidents"
          className="text-sm text-primary hover:text-primary/80 transition-colors"
        >
          View All →
        </Link>
      </div>

      <div className="space-y-3 max-h-[500px] overflow-y-auto custom-scrollbar">
        <AnimatePresence mode="popLayout">
          {displayedIncidents.map((incident, index) => {
            const config = severityConfig[incident.severity];

            return (
              <motion.div
                key={incident.id}
                initial={{ opacity: 0, x: -20 }}
                animate={{ opacity: 1, x: 0 }}
                exit={{ opacity: 0, x: 20 }}
                transition={{ delay: index * 0.05 }}
              >
                <Link
                  to={`/incident/${incident.id}`}
                  className={`block p-4 rounded-lg border ${config.bg} ${config.border} ${config.pulse} hover:border-primary/50 transition-all group`}
                >
                  <div className="flex items-start gap-3">
                    <div
                      className="w-8 h-8 rounded-lg flex items-center justify-center flex-shrink-0 mt-0.5"
                      style={{
                        backgroundColor: `${config.color}20`,
                        border: `1px solid ${config.color}40`,
                      }}
                    >
                      <AlertTriangle
                        className="w-4 h-4"
                        style={{ color: config.color }}
                      />
                    </div>

                    <div className="flex-1 min-w-0">
                      <div className="flex items-start justify-between gap-2 mb-1">
                        <h4 className="font-medium text-foreground text-sm truncate group-hover:text-primary transition-colors">
                          {incident.title}
                        </h4>
                        <span
                          className="text-xs font-semibold uppercase px-2 py-0.5 rounded-full flex-shrink-0"
                          style={{
                            color: config.color,
                            backgroundColor: `${config.color}20`,
                          }}
                        >
                          {incident.severity}
                        </span>
                      </div>

                      <div className="flex items-center gap-3 text-xs text-muted-foreground">
                        <span className="flex items-center gap-1">
                          <Clock className="w-3 h-3" />
                          {incident.timestamp}
                        </span>
                        <span>•</span>
                        <span>{incident.status}</span>
                      </div>
                    </div>
                  </div>
                </Link>
              </motion.div>
            );
          })}
        </AnimatePresence>

        {displayedIncidents.length === 0 && (
          <div className="text-center py-12 text-muted-foreground">
            <p>No recent incidents</p>
          </div>
        )}
      </div>

      <style>{`
        .custom-scrollbar::-webkit-scrollbar {
          width: 6px;
        }
        .custom-scrollbar::-webkit-scrollbar-track {
          background: hsl(var(--muted) / 0.2);
          border-radius: 3px;
        }
        .custom-scrollbar::-webkit-scrollbar-thumb {
          background: hsl(var(--primary) / 0.3);
          border-radius: 3px;
        }
        .custom-scrollbar::-webkit-scrollbar-thumb:hover {
          background: hsl(var(--primary) / 0.5);
        }
      `}</style>
    </div>
  );
}
