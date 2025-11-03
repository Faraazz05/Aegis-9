/**
 * Approval Card - Governor XAI Decision Panel
 * Explainable AI decision interface
 */

import { useEffect, useState } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import { Button } from '@/components/ui/button';
import { CheckCircle, XCircle, AlertTriangle } from 'lucide-react';
import { Doughnut } from 'react-chartjs-2';
import { Chart as ChartJS, ArcElement, Tooltip, Legend } from 'chart.js';
import { toast } from 'sonner';
import config from '@/config/config';
import apiClient from '@/lib/api';

ChartJS.register(ArcElement, Tooltip, Legend);

export default function ApprovalCard() {
  const { id } = useParams();
  const navigate = useNavigate();
  const [approval, setApproval] = useState<any>(null);
  const [isSubmitting, setIsSubmitting] = useState(false);

  useEffect(() => {
    loadApproval();
  }, [id]);

  const loadApproval = async () => {
    try {
      const response = await apiClient.get<any>(config.endpoints.approvalById(id!));
      setApproval(response);
    } catch (error) {
      console.error('[ApprovalCard] Failed to load approval:', error);
    }
  };

  const handleDecision = async (approved: boolean) => {
    setIsSubmitting(true);

    try {
      await apiClient.post(config.endpoints.approvalDecide(id!), {
        approved,
        userId: 'current-user-id',
      });

      toast.success(
        approved ? 'Approval granted' : 'Approval rejected'
      );
      
      if (approved) {
        // Navigate to Supply page
        navigate('/supply');
      } else {
        navigate(`/incident/${approval.incidentId}`);
      }
    } catch (error) {
      toast.error('Failed to submit decision');
      console.error(error);
    } finally {
      setIsSubmitting(false);
    }
  };

  if (!approval) {
    return (
      <div className="flex items-center justify-center min-h-[400px]">
        <p className="text-muted-foreground">Loading approval...</p>
      </div>
    );
  }

  const confidenceData = {
    datasets: [
      {
        data: [approval.confidence, 100 - approval.confidence],
        backgroundColor: [
          'rgba(38, 227, 159, 0.8)',
          'rgba(107, 114, 128, 0.2)',
        ],
        borderWidth: 0,
      },
    ],
  };

  return (
    <div className="max-w-5xl mx-auto space-y-6 fade-in-up">
      <div>
        <h1 className="text-4xl font-headers font-bold text-foreground mb-2">
          Governor AI Approval
        </h1>
        <p className="text-muted-foreground">
          Explainable AI decision for Incident {approval.incidentId}
        </p>
      </div>

      {/* Decision Summary */}
      <div className="glass rounded-lg p-6">
        <h2 className="text-xl font-headers font-semibold text-foreground mb-4">
          Recommended Decision
        </h2>
        <p className="text-foreground text-lg mb-4">{approval.decision}</p>
        <div className="bg-secondary/30 rounded-lg p-4">
          <p className="text-sm text-muted-foreground">{approval.reasoning}</p>
        </div>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        {/* Confidence Gauge */}
        <div className="glass rounded-lg p-6">
          <h3 className="text-lg font-headers font-semibold text-foreground mb-4">
            Confidence Score
          </h3>
          <div className="flex items-center justify-center mb-4">
            <div className="w-48 h-48 relative">
              <Doughnut
                data={confidenceData}
                options={{
                  cutout: '70%',
                  plugins: {
                    legend: { display: false },
                    tooltip: { enabled: false },
                  },
                }}
              />
              <div className="absolute inset-0 flex items-center justify-center">
                <div className="text-center">
                  <p className="text-4xl font-headers font-bold text-accent">
                    {approval.confidence}%
                  </p>
                  <p className="text-sm text-muted-foreground">Confidence</p>
                </div>
              </div>
            </div>
          </div>
        </div>

        {/* Policy Compliance */}
        <div className="glass rounded-lg p-6">
          <h3 className="text-lg font-headers font-semibold text-foreground mb-4">
            Policy Compliance
          </h3>
          <div className="space-y-3">
            {approval.policies.map((policy: any, index: number) => (
              <div
                key={index}
                className="flex items-start gap-3 p-3 rounded-lg bg-secondary/30"
              >
                {policy.status === 'compliant' ? (
                  <CheckCircle className="w-5 h-5 text-accent flex-shrink-0 mt-0.5" />
                ) : policy.status === 'warning' ? (
                  <AlertTriangle className="w-5 h-5 text-warning flex-shrink-0 mt-0.5" />
                ) : (
                  <XCircle className="w-5 h-5 text-destructive flex-shrink-0 mt-0.5" />
                )}
                <div className="flex-1">
                  <p className="font-medium text-foreground text-sm">
                    {policy.name}
                  </p>
                  <p className="text-xs text-muted-foreground">
                    {policy.details}
                  </p>
                </div>
              </div>
            ))}
          </div>
        </div>
      </div>

      {/* Trade-offs */}
      <div className="glass rounded-lg p-6">
        <h3 className="text-lg font-headers font-semibold text-foreground mb-4">
          Decision Trade-offs
        </h3>
        <div className="overflow-x-auto">
          <table className="w-full">
            <thead className="border-b border-border">
              <tr>
                <th className="px-4 py-3 text-left text-sm font-medium text-muted-foreground">
                  Option
                </th>
                <th className="px-4 py-3 text-left text-sm font-medium text-muted-foreground">
                  Pros
                </th>
                <th className="px-4 py-3 text-left text-sm font-medium text-muted-foreground">
                  Cons
                </th>
                <th className="px-4 py-3 text-left text-sm font-medium text-muted-foreground">
                  Score
                </th>
              </tr>
            </thead>
            <tbody className="divide-y divide-border">
              {approval.tradeoffs.map((option: any, index: number) => (
                <tr key={index}>
                  <td className="px-4 py-3 font-medium text-foreground">
                    {option.option}
                  </td>
                  <td className="px-4 py-3">
                    <ul className="text-sm text-muted-foreground space-y-1">
                      {option.pros.map((pro: string, i: number) => (
                        <li key={i}>+ {pro}</li>
                      ))}
                    </ul>
                  </td>
                  <td className="px-4 py-3">
                    <ul className="text-sm text-muted-foreground space-y-1">
                      {option.cons.map((con: string, i: number) => (
                        <li key={i}>- {con}</li>
                      ))}
                    </ul>
                  </td>
                  <td className="px-4 py-3">
                    <span className="text-lg font-headers font-bold text-accent">
                      {option.score}
                    </span>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>

      {/* Actions */}
      <div className="glass rounded-lg p-6 flex items-center justify-between">
        <p className="text-sm text-muted-foreground">
          Review the AI recommendation and make your decision
        </p>
        <div className="flex items-center gap-2">
          <Button
            variant="outline"
            onClick={() => handleDecision(false)}
            disabled={isSubmitting}
            className="gap-2"
          >
            <XCircle className="w-4 h-4" />
            Reject
          </Button>
          <Button
            onClick={() => handleDecision(true)}
            disabled={isSubmitting}
            className="gap-2"
          >
            <CheckCircle className="w-4 h-4" />
            Approve
          </Button>
        </div>
      </div>
    </div>
  );
}
