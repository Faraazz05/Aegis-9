/**
 * AuditConsole - Compliance and Evidence Logger
 * Unified audit reports, export options, and compliance tracking
 */

import { useEffect, useState } from 'react';
import { Download, FileText, Shield, AlertCircle } from 'lucide-react';
import { Button } from '@/components/ui/button';
import { Card } from '@/components/ui/card';
import { Badge } from '@/components/ui/badge';
import config from '@/config/config';
import apiClient from '@/lib/api';

interface AuditLog {
  id: string;
  incidentId: string;
  action: string;
  agent: string;
  timestamp: string;
  details: string;
  complianceStatus: 'compliant' | 'non-compliant' | 'pending';
}

export default function AuditConsole() {
  const [logs, setLogs] = useState<AuditLog[]>([]);
  const [loading, setLoading] = useState(true);
  const [filter, setFilter] = useState<'all' | 'compliant' | 'non-compliant' | 'pending'>('all');

  useEffect(() => {
    loadAuditLogs();
  }, []);

  const loadAuditLogs = async () => {
    try {
      setLoading(true);
      // TODO: Integrate with IBM watsonx for compliance analysis
      const response = await apiClient.get<any>(config.endpoints.auditLogs);
      setLogs(response.logs || response.data || []);
    } catch (error) {
      console.error('[AuditConsole] Failed to load audit logs:', error);
    } finally {
      setLoading(false);
    }
  };

  const exportAuditTrail = async (format: 'json' | 'csv' | 'pdf') => {
    try {
      // TODO: Connect to LangFlow for automated compliance reporting
      const data = await apiClient.get(`${config.endpoints.auditExport}?format=${format}`);
      // Trigger download
      const blob = new Blob([JSON.stringify(data)], { type: 'application/json' });
      const url = URL.createObjectURL(blob);
      const a = document.createElement('a');
      a.href = url;
      a.download = `audit-trail-${Date.now()}.${format}`;
      a.click();
    } catch (error) {
      console.error('[AuditConsole] Failed to export audit trail:', error);
    }
  };

  const generateComplianceReport = async () => {
    try {
      const data = await apiClient.post(config.endpoints.auditComplianceReport);
      console.log('[AuditConsole] Compliance report:', data);
    } catch (error) {
      console.error('[AuditConsole] Failed to generate compliance report:', error);
    }
  };

  const filteredLogs = logs.filter(log =>
    filter === 'all' ? true : log.complianceStatus === filter
  );

  const getComplianceColor = (status: AuditLog['complianceStatus']) => {
    switch (status) {
      case 'compliant': return 'bg-accent text-white';
      case 'non-compliant': return 'bg-alert text-white';
      default: return 'bg-warning text-black';
    }
  };

  return (
    <div className="space-y-6 fade-in-up">
      {/* Header */}
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-4xl font-headers font-bold text-foreground mb-2">
            Audit Console
          </h1>
          <p className="text-muted-foreground">
            Immutable audit trails and compliance monitoring
          </p>
        </div>

        <div className="flex items-center gap-2">
          {/* TODO: Connect export buttons to /api/v1/audit/export?format=json */}
          <Button variant="outline" onClick={() => exportAuditTrail('json')} className="gap-2">
            <Download className="w-4 h-4" />
            Export JSON
          </Button>
          <Button variant="outline" onClick={() => exportAuditTrail('csv')} className="gap-2">
            <Download className="w-4 h-4" />
            Export CSV
          </Button>
          <Button onClick={generateComplianceReport} className="gap-2">
            <FileText className="w-4 h-4" />
            Compliance Report
          </Button>
        </div>
      </div>

      {/* Filters */}
      <div className="flex items-center gap-2">
        {(['all', 'compliant', 'non-compliant', 'pending'] as const).map((f) => (
          <Button
            key={f}
            variant={filter === f ? 'default' : 'outline'}
            size="sm"
            onClick={() => setFilter(f)}
            className="capitalize"
          >
            {f.replace('-', ' ')}
          </Button>
        ))}
      </div>

      {/* Audit Logs */}
      {loading ? (
        <div className="text-center py-12">
          <p className="text-muted-foreground">Loading audit logs...</p>
        </div>
      ) : (
        <div className="space-y-3">
          {filteredLogs.map((log) => (
            <Card key={log.id} className="glass p-6">
              <div className="flex items-start justify-between">
                <div className="flex-1">
                  <div className="flex items-center gap-3 mb-2">
                    <Shield className="w-5 h-5 text-primary" />
                    <h3 className="text-lg font-headers font-semibold text-foreground">
                      {log.action}
                    </h3>
                    <Badge className={getComplianceColor(log.complianceStatus)}>
                      {log.complianceStatus}
                    </Badge>
                  </div>
                  <p className="text-sm text-muted-foreground mb-2">
                    Incident: {log.incidentId} • Agent: {log.agent}
                  </p>
                  <p className="text-sm text-foreground mb-3">{log.details}</p>
                  <p className="text-xs text-muted-foreground">{log.timestamp}</p>
                </div>
                {log.complianceStatus === 'non-compliant' && (
                  <AlertCircle className="w-6 h-6 text-alert ml-4" />
                )}
              </div>
            </Card>
          ))}
        </div>
      )}

      {filteredLogs.length === 0 && !loading && (
        <div className="text-center py-12 glass rounded-lg">
          <p className="text-muted-foreground">No audit logs found for the selected filter</p>
        </div>
      )}
    </div>
  );
}
