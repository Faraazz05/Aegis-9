/**
 * Agent Status Card Component
 * Enhanced with live status, glassmorphism, and animations
 * Displays individual agent status, capabilities, and real-time updates
 */

import { motion } from 'framer-motion';
import { Link } from 'react-router-dom';
import { Tooltip, TooltipContent, TooltipProvider, TooltipTrigger } from '@/components/ui/tooltip';

// AgentCard.tsx 
export interface AgentCardProps {
  id: string;
  name: string;
  role: string;
  status: string;
  icon: string;
  last_activity?: string;
  load_percentage?: number; // 0 to 100
  active_tasks?: number;
  currentTask: string;
  tasksCompleted: number; 
}

export default function AgentCard({
  id,
  name,
  role,
  status,
  last_activity,
  load_percentage = 0,
  active_tasks = 0,
}: AgentCardProps) {
  const agentLogo = `/img/agents/${id.toLowerCase()}.jpg`;

  // Map backend status to display with status indicators
  const statusMap = {
    active: { label: 'Online', emoji: '🟢', color: '#10B981', glowColor: 'rgba(16, 185, 129, 0.3)' },
    busy: { label: 'Online', emoji: '🟢', color: '#10B981', glowColor: 'rgba(16, 185, 129, 0.3)' },
    idle: { label: 'Idle', emoji: '🟡', color: '#F59E0B', glowColor: 'rgba(245, 158, 11, 0.3)' },
    error: { label: 'Offline', emoji: '🔴', color: '#EF4444', glowColor: 'rgba(239, 68, 68, 0.3)' },
  };

  const displayStatus = statusMap[status] || statusMap.idle;

  // Format timestamp for hover display
  const formatTimestamp = (timestamp?: string) => {
    if (!timestamp) return 'No recent activity';
    try {
      return new Date(timestamp).toLocaleString('en-US', {
        month: 'short',
        day: 'numeric',
        hour: '2-digit',
        minute: '2-digit',
      });
    } catch {
      return 'Invalid date';
    }
  };

  return (
    <TooltipProvider>
      <Tooltip>
        <TooltipTrigger asChild>
          <Link to="/agents">
            <motion.div
              initial={{ opacity: 0, y: 20 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ duration: 0.3 }}
              whileHover={{ scale: 1.03 }}
              className="group relative overflow-hidden rounded-lg p-4 backdrop-blur-md bg-gradient-to-b from-[#02101D]/80 via-[#092842]/80 to-[#1C4368]/80 border border-cyan-700/20 shadow-inner cursor-pointer transition-all duration-300 hover:border-cyan-500/40 hover:shadow-lg"
            >
              {/* Glassmorphism background with animated gradient */}
              <div className="absolute inset-0 bg-gradient-to-br from-[#0F62FE]/5 via-[#26E39F]/5 to-[#0F62FE]/5 opacity-0 group-hover:opacity-100 transition-opacity duration-500" />
              
              {/* Animated background glow - gentle movement */}
              <motion.div
                className="absolute inset-0 bg-gradient-to-r from-[#0F62FE]/10 via-[#26E39F]/10 to-[#0F62FE]/10"
                animate={{
                  backgroundPosition: ['0% 50%', '100% 50%', '0% 50%'],
                }}
                transition={{
                  duration: 8,
                  repeat: Infinity,
                  ease: 'linear',
                }}
                style={{
                  backgroundSize: '200% 200%',
                }}
              />

              {/* Live pulse effect for active status */}
              {(status === 'active' || status === 'busy') && (
                <>
                  {/* Outer pulse ring */}
                  <motion.div
                    className="absolute top-4 right-4 w-3 h-3 rounded-full"
                    style={{ backgroundColor: displayStatus.glowColor }}
                    animate={{
                      scale: [1, 2.5, 1],
                      opacity: [0.8, 0, 0.8],
                    }}
                    transition={{
                      duration: 2,
                      repeat: Infinity,
                      ease: 'easeInOut',
                    }}
                  />
                  {/* Inner pulse dot */}
                  <motion.div
                    className="absolute top-4 right-4 w-3 h-3 rounded-full"
                    style={{ backgroundColor: displayStatus.color }}
                    animate={{
                      opacity: [1, 0.6, 1],
                    }}
                    transition={{
                      duration: 1.5,
                      repeat: Infinity,
                      ease: 'easeInOut',
                    }}
                  />
                </>
              )}

              {/* Idle status indicator */}
              {status === 'idle' && (
                <div
                  className="absolute top-4 right-4 w-3 h-3 rounded-full"
                  style={{ backgroundColor: displayStatus.color }}
                />
              )}

              {/* Offline status indicator */}
              {status === 'error' && (
                <motion.div
                  className="absolute top-4 right-4 w-3 h-3 rounded-full"
                  style={{ backgroundColor: displayStatus.color }}
                  animate={{ opacity: [1, 0.3, 1] }}
                  transition={{ duration: 1, repeat: Infinity }}
                />
              )}

              <div className="relative z-10 flex items-start gap-3">
                {/* Agent Logo with hover effect */}
                <motion.div
                  className="w-14 h-14 rounded-lg overflow-hidden border border-cyan-700/30 shadow-md flex-shrink-0"
                  whileHover={{ scale: 1.05, rotate: 2 }}
                  transition={{ duration: 0.2 }}
                >
                  <img
                    src={agentLogo}
                    alt={name}
                    className="w-full h-full object-cover group-hover:brightness-110 transition-all duration-300"
                    onError={(e) => {
                      // Fallback to placeholder if image fails to load
                      const target = e.target as HTMLImageElement;
                      target.src = '/img/agents/aegis9_logo.jpg';
                    }}
                  />
                </motion.div>

                <div className="flex-1 min-w-0">
                  {/* Agent Name */}
                  <h3 className="text-base font-headers font-semibold text-foreground mb-1 truncate group-hover:text-[#0F62FE] transition-colors duration-200">
                    {name}
                  </h3>
                  
                  {/* Role Summary */}
                  <p className="text-xs text-muted-foreground mb-2 line-clamp-1">
                    {role}
                  </p>
                  
                  {/* Status Indicator Row */}
                  <div className="flex items-center gap-2 mb-2">
                    <span className="text-base">{displayStatus.emoji}</span>
                    <span
                      className="text-xs font-medium"
                      style={{ color: displayStatus.color }}
                    >
                      {displayStatus.label}
                    </span>
                    {active_tasks > 0 && (
                      <span className="text-xs text-muted-foreground">
                        • {active_tasks} task{active_tasks !== 1 ? 's' : ''}
                      </span>
                    )}
                  </div>

                  {/* Load indicator bar */}
                  {load_percentage > 0 && (
                    <div className="w-full bg-gray-700/30 rounded-full h-1.5 overflow-hidden">
                      <motion.div
                        className="h-full rounded-full"
                        initial={{ width: 0 }}
                        animate={{ width: `${load_percentage}%` }}
                        transition={{ duration: 1, ease: 'easeOut' }}
                        style={{
                          backgroundColor:
                            load_percentage > 75
                              ? '#EF4444'
                              : load_percentage > 50
                              ? '#F59E0B'
                              : '#26E39F',
                        }}
                      />
                    </div>
                  )}
                </div>
              </div>

              {/* Hover overlay with timestamp - appears on hover */}
              <motion.div
                className="absolute bottom-0 left-0 right-0 px-4 py-2 bg-gradient-to-t from-black/60 to-transparent"
                initial={{ opacity: 0, y: 10 }}
                whileHover={{ opacity: 1, y: 0 }}
                transition={{ duration: 0.2 }}
              >
                <p className="text-xs text-gray-300 truncate">
                  Last updated: {formatTimestamp(last_activity)}
                </p>
              </motion.div>
            </motion.div>
          </Link>
        </TooltipTrigger>
        <TooltipContent>
          <p>Click to view details in Agent Network Page</p>
        </TooltipContent>
      </Tooltip>
    </TooltipProvider>
  );
}
