/**
 * Analytics - Metrics Dashboard
 * Charts and visualizations for incident frequency, uptime, and response times
 */

import { useEffect, useState } from 'react';
import { Line, Bar, Doughnut } from 'react-chartjs-2';
import {
  Chart as ChartJS,
  CategoryScale,
  LinearScale,
  PointElement,
  LineElement,
  BarElement,
  ArcElement,
  Title,
  Tooltip,
  Legend,
} from 'chart.js';
import { Card } from '@/components/ui/card';
import { TrendingUp, Activity, Clock, CheckCircle } from 'lucide-react';
import config from '@/config/config';
import apiClient from '@/lib/api';

ChartJS.register(
  CategoryScale,
  LinearScale,
  PointElement,
  LineElement,
  BarElement,
  ArcElement,
  Title,
  Tooltip,
  Legend
);

export default function Analytics() {
  const [metrics, setMetrics] = useState<any>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    loadAnalytics();
  }, []);

  const loadAnalytics = async () => {
    try {
      setLoading(true);
      // TODO: Integrate with IBM watsonx for predictive analytics
      const data = await apiClient.get(config.endpoints.metrics);
      setMetrics(data);
    } catch (error) {
      console.error('[Analytics] Failed to load analytics:', error);
    } finally {
      setLoading(false);
    }
  };

  const incidentTrendData = {
    labels: ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun'],
    datasets: [
      {
        label: 'Incidents',
        data: [12, 19, 15, 25, 22, 30],
        borderColor: '#0F62FE',
        backgroundColor: 'rgba(15, 98, 254, 0.1)',
        tension: 0.4,
      },
    ],
  };

  const severityDistribution = {
    labels: ['Critical', 'High', 'Medium', 'Low'],
    datasets: [
      {
        data: [15, 35, 40, 10],
        backgroundColor: ['#FF4C4C', '#FFD166', '#58A6FF', '#26E39F'],
      },
    ],
  };

  const responseTimeData = {
    labels: ['Week 1', 'Week 2', 'Week 3', 'Week 4'],
    datasets: [
      {
        label: 'Avg Response Time (min)',
        data: [8.5, 7.2, 9.1, 6.8],
        backgroundColor: '#26E39F',
      },
    ],
  };

  const chartOptions = {
    responsive: true,
    maintainAspectRatio: false,
    plugins: {
      legend: {
        labels: {
          color: '#E3F2FD',
        },
      },
    },
    scales: {
      x: {
        ticks: { color: '#AAB4BF' },
        grid: { color: 'rgba(255, 255, 255, 0.1)' },
      },
      y: {
        ticks: { color: '#AAB4BF' },
        grid: { color: 'rgba(255, 255, 255, 0.1)' },
      },
    },
  };

  if (loading) {
    return (
      <div className="text-center py-12">
        <p className="text-muted-foreground">Loading analytics...</p>
      </div>
    );
  }

  return (
    <div className="space-y-6 fade-in-up">
      {/* Header */}
      <div>
        <h1 className="text-4xl font-headers font-bold text-foreground mb-2">
          Analytics Dashboard
        </h1>
        <p className="text-muted-foreground">
          Incident trends, performance metrics, and insights
        </p>
      </div>

      {/* KPI Summary */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
        <Card className="glass p-6">
          <div className="flex items-center justify-between">
            <div>
              <p className="text-sm text-muted-foreground mb-1">Total Incidents</p>
              <p className="text-3xl font-headers font-bold text-foreground">142</p>
            </div>
            <Activity className="w-8 h-8 text-primary" />
          </div>
        </Card>
        <Card className="glass p-6">
          <div className="flex items-center justify-between">
            <div>
              <p className="text-sm text-muted-foreground mb-1">Avg Response</p>
              <p className="text-3xl font-headers font-bold text-foreground">8.5m</p>
            </div>
            <Clock className="w-8 h-8 text-info" />
          </div>
        </Card>
        <Card className="glass p-6">
          <div className="flex items-center justify-between">
            <div>
              <p className="text-sm text-muted-foreground mb-1">SLA Compliance</p>
              <p className="text-3xl font-headers font-bold text-foreground">94.2%</p>
            </div>
            <CheckCircle className="w-8 h-8 text-accent" />
          </div>
        </Card>
        <Card className="glass p-6">
          <div className="flex items-center justify-between">
            <div>
              <p className="text-sm text-muted-foreground mb-1">Resolution Rate</p>
              <p className="text-3xl font-headers font-bold text-foreground">87%</p>
            </div>
            <TrendingUp className="w-8 h-8 text-warning" />
          </div>
        </Card>
      </div>

      {/* Charts */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <Card className="glass p-6">
          <h3 className="text-lg font-headers font-semibold text-foreground mb-4">
            Incident Trend (6 Months)
          </h3>
          <div className="h-64">
            <Line data={incidentTrendData} options={chartOptions} />
          </div>
        </Card>

        <Card className="glass p-6">
          <h3 className="text-lg font-headers font-semibold text-foreground mb-4">
            Severity Distribution
          </h3>
          <div className="h-64">
            <Doughnut
              data={severityDistribution}
              options={{ responsive: true, maintainAspectRatio: false }}
            />
          </div>
        </Card>

        <Card className="glass p-6 lg:col-span-2">
          <h3 className="text-lg font-headers font-semibold text-foreground mb-4">
            Average Response Time (Weekly)
          </h3>
          <div className="h-64">
            <Bar data={responseTimeData} options={chartOptions} />
          </div>
        </Card>
      </div>
    </div>
  );
}
