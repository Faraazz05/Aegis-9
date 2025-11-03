/**
 * KPI Widget Component
 * Displays key performance indicators with animated values
 */

import { motion } from 'framer-motion';
import { LucideIcon } from 'lucide-react';

interface KPIWidgetProps {
  title: string;
  value: string | number;
  change?: string;
  trend?: 'up' | 'down' | 'neutral';
  icon: LucideIcon;
  color?: string;
}

export default function KPIWidget({
  title,
  value,
  change,
  trend = 'neutral',
  icon: Icon,
  color = '#0F62FE',
}: KPIWidgetProps) {
  const trendConfig = {
    up: { color: 'text-accent', symbol: '↑' },
    down: { color: 'text-destructive', symbol: '↓' },
    neutral: { color: 'text-muted-foreground', symbol: '→' },
  };

  const trendStyle = trendConfig[trend];

  return (
    <motion.div
      initial={{ opacity: 0, scale: 0.95 }}
      animate={{ opacity: 1, scale: 1 }}
      transition={{ duration: 0.3 }}
      className="glass-hover rounded-lg p-6"
    >
      <div className="flex items-center justify-between mb-4">
        <h3 className="text-sm font-medium text-muted-foreground uppercase tracking-wider">
          {title}
        </h3>
        <div
          className="w-10 h-10 rounded-lg flex items-center justify-center"
          style={{
            backgroundColor: `${color}20`,
            border: `1px solid ${color}40`,
          }}
        >
          <Icon className="w-5 h-5" style={{ color }} />
        </div>
      </div>

      <div className="flex items-end justify-between">
        <motion.div
          initial={{ opacity: 0, y: 10 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ delay: 0.1, duration: 0.4 }}
        >
          <p className="text-3xl font-headers font-bold text-foreground">
            {value}
          </p>
        </motion.div>

        {change && (
          <div className={`flex items-center gap-1 ${trendStyle.color} text-sm font-medium`}>
            <span>{trendStyle.symbol}</span>
            <span>{change}</span>
          </div>
        )}
      </div>
    </motion.div>
  );
}
