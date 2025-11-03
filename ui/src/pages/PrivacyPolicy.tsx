/**
 * PrivacyPolicy - Data Usage and Terms
 * Privacy policy and data usage information for AEGIS-9
 */

import { Shield, Lock, Database, Eye } from 'lucide-react';
import { Card } from '@/components/ui/card';

export default function PrivacyPolicy() {
  return (
    <div className="max-w-4xl mx-auto space-y-6 fade-in-up">
      <div className="text-center mb-8">
        <h1 className="text-4xl font-headers font-bold text-foreground mb-2">
          Privacy Policy
        </h1>
        <p className="text-muted-foreground">
          How AEGIS-9 protects and uses your data
        </p>
      </div>

      <Card className="glass p-8">
        <div className="space-y-8">
          {/* Data Collection */}
          <section>
            <div className="flex items-center gap-3 mb-4">
              <Database className="w-6 h-6 text-primary" />
              <h2 className="text-2xl font-headers font-bold text-foreground">
                Data Collection
              </h2>
            </div>
            <p className="text-foreground mb-3">
              AEGIS-9 collects the following data to provide disaster response coordination:
            </p>
            <ul className="list-disc list-inside space-y-2 text-foreground">
              <li>Incident reports and associated metadata</li>
              <li>User actions and agent interactions</li>
              <li>System performance metrics and logs</li>
              <li>Crew assignment and scheduling data</li>
              <li>Inventory and procurement records</li>
            </ul>
          </section>

          {/* Data Usage */}
          <section>
            <div className="flex items-center gap-3 mb-4">
              <Eye className="w-6 h-6 text-info" />
              <h2 className="text-2xl font-headers font-bold text-foreground">
                Data Usage
              </h2>
            </div>
            <p className="text-foreground mb-3">
              Your data is used exclusively for:
            </p>
            <ul className="list-disc list-inside space-y-2 text-foreground">
              <li>Coordinating emergency response operations</li>
              <li>Training and improving AI agents via IBM watsonx</li>
              <li>Generating compliance and audit reports</li>
              <li>Analyzing incident patterns and trends</li>
              <li>Optimizing resource allocation and scheduling</li>
            </ul>
          </section>

          {/* Data Protection */}
          <section>
            <div className="flex items-center gap-3 mb-4">
              <Shield className="w-6 h-6 text-accent" />
              <h2 className="text-2xl font-headers font-bold text-foreground">
                Data Protection
              </h2>
            </div>
            <p className="text-foreground mb-3">
              AEGIS-9 implements industry-standard security measures:
            </p>
            <ul className="list-disc list-inside space-y-2 text-foreground">
              <li>End-to-end encryption for data transmission</li>
              <li>Secure authentication and authorization (JWT)</li>
              <li>Immutable audit trails for compliance</li>
              <li>Regular security audits and penetration testing</li>
              <li>Role-based access control (RBAC)</li>
            </ul>
          </section>

          {/* Data Retention */}
          <section>
            <div className="flex items-center gap-3 mb-4">
              <Lock className="w-6 h-6 text-warning" />
              <h2 className="text-2xl font-headers font-bold text-foreground">
                Data Retention
              </h2>
            </div>
            <p className="text-foreground mb-3">
              Data retention policies:
            </p>
            <ul className="list-disc list-inside space-y-2 text-foreground">
              <li>Incident data: Retained for 7 years for compliance</li>
              <li>Audit logs: Permanently stored in immutable format</li>
              <li>Performance metrics: Retained for 2 years</li>
              <li>User data: Deleted upon account termination</li>
            </ul>
          </section>

          {/* Third-Party Services */}
          <section>
            <h2 className="text-2xl font-headers font-bold text-foreground mb-4">
              Third-Party Services
            </h2>
            <p className="text-foreground mb-3">
              AEGIS-9 integrates with the following third-party services:
            </p>
            <ul className="list-disc list-inside space-y-2 text-foreground">
              <li>
                <strong>IBM watsonx Orchestrate:</strong> AI agent reasoning and decision-making
              </li>
              <li>
                <strong>ElevenLabs:</strong> Voice synthesis for audio briefings
              </li>
              <li>
                <strong>LangFlow:</strong> Autonomous agent workflow orchestration
              </li>
            </ul>
            <p className="text-muted-foreground mt-3 text-sm">
              Each service adheres to its own privacy policy. No personally identifiable
              information (PII) is shared without explicit consent.
            </p>
          </section>

          {/* Contact */}
          <section className="pt-6 border-t border-border">
            <h2 className="text-2xl font-headers font-bold text-foreground mb-4">
              Contact & Compliance
            </h2>
            <p className="text-foreground">
              For privacy concerns or data access requests, contact:{' '}
              <a href="mailto:privacy@aegis9.com" className="text-primary hover:underline">
                privacy@aegis9.com
              </a>
            </p>
            <p className="text-muted-foreground mt-4 text-sm">
              Last updated: January 2025 • Version 1.0.0
            </p>
          </section>
        </div>
      </Card>
    </div>
  );
}
