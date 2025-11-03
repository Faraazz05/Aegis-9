/**
 * Planner - Work Order and Task Management
 * Full task manager with crew assignment and status tracking
 */

import { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import { Plus, CheckCircle, Clock, AlertCircle, Download } from 'lucide-react';
import { Button } from '@/components/ui/button';
import { Card } from '@/components/ui/card';
import { Badge } from '@/components/ui/badge';
import config from '@/config/config';
import apiClient from '@/lib/api';

interface Task {
  id: string;
  incidentId: string;
  title: string;
  description: string;
  status: 'pending' | 'in-progress' | 'completed' | 'blocked';
  priority: 'low' | 'medium' | 'high' | 'critical';
  assignedCrew?: string;
  createdAt: string;
  dueDate?: string;
}

export default function Planner() {
  const [tasks, setTasks] = useState<Task[]>([]);
  const [loading, setLoading] = useState(true);
  const [filter, setFilter] = useState<'all' | 'pending' | 'in-progress' | 'completed'>('all');

  useEffect(() => {
    loadTasks();
  }, []);

  const loadTasks = async () => {
    try {
      setLoading(true);
      // TODO: Integrate with IBM watsonx for intelligent task prioritization
      const response = await apiClient.get<any>(config.endpoints.tasks);
      setTasks(response.tasks || response.data || []);
    } catch (error) {
      console.error('[Planner] Failed to load tasks:', error);
    } finally {
      setLoading(false);
    }
  };

  const updateTaskStatus = async (taskId: string, newStatus: Task['status']) => {
    try {
      // TODO: Connect to LangFlow for autonomous task status updates
      await apiClient.put(config.endpoints.taskById(taskId), { status: newStatus });
      await loadTasks();
    } catch (error) {
      console.error('[Planner] Failed to update task:', error);
    }
  };

  const filteredTasks = tasks.filter(task => 
    filter === 'all' ? true : task.status === filter
  );

  const getStatusIcon = (status: Task['status']) => {
    switch (status) {
      case 'completed': return <CheckCircle className="w-5 h-5 text-accent" />;
      case 'in-progress': return <Clock className="w-5 h-5 text-info" />;
      case 'blocked': return <AlertCircle className="w-5 h-5 text-alert" />;
      default: return <Clock className="w-5 h-5 text-muted-foreground" />;
    }
  };

  const getPriorityColor = (priority: Task['priority']) => {
    switch (priority) {
      case 'critical': return 'bg-alert text-white';
      case 'high': return 'bg-warning text-black';
      case 'medium': return 'bg-info text-white';
      default: return 'bg-muted text-foreground';
    }
  };

  return (
    <div className="space-y-6 fade-in-up">
      {/* Header */}
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-4xl font-headers font-bold text-foreground mb-2">
            Planner - Work Orders
          </h1>
          <p className="text-muted-foreground">
            Manage and track all work orders and tasks
          </p>
        </div>

        <div className="flex items-center gap-3">
          <Button variant="outline" className="gap-2">
            <Download className="w-4 h-4" />
            Export Tasks
          </Button>
        <div className="flex gap-2">
          <Link to="/scheduler">
            <Button variant="outline">
              View Scheduler
            </Button>
          </Link>
          <Link to="/audit">
            <Button>
              Continue to Audit
            </Button>
          </Link>
        </div>
        </div>
      </div>

      {/* Filters */}
      <div className="flex items-center gap-2">
        {(['all', 'pending', 'in-progress', 'completed'] as const).map((f) => (
          <Button
            key={f}
            variant={filter === f ? 'default' : 'outline'}
            onClick={() => setFilter(f)}
            className="capitalize"
          >
            {f.replace('-', ' ')}
          </Button>
        ))}
      </div>

      {/* Tasks Grid */}
      {loading ? (
        <div className="text-center py-12">
          <p className="text-muted-foreground">Loading tasks...</p>
        </div>
      ) : (
        <div className="grid grid-cols-1 lg:grid-cols-2 gap-4">
          {filteredTasks.map((task) => (
            <Card key={task.id} className="glass p-6">
              <div className="flex items-start justify-between mb-4">
                <div className="flex items-center gap-3">
                  {getStatusIcon(task.status)}
                  <div>
                    <h3 className="text-lg font-headers font-semibold text-foreground">
                      {task.title}
                    </h3>
                    <p className="text-sm text-muted-foreground">
                      Incident: {task.incidentId}
                    </p>
                  </div>
                </div>
                <Badge className={getPriorityColor(task.priority)}>
                  {task.priority}
                </Badge>
              </div>

              <p className="text-sm text-foreground mb-4">{task.description}</p>

              <div className="flex items-center justify-between text-xs text-muted-foreground">
                <span>Created: {task.createdAt}</span>
                {task.assignedCrew && <span>Crew: {task.assignedCrew}</span>}
              </div>

              <div className="flex items-center gap-2 mt-4">
                {task.status !== 'completed' && (
                  <>
                    <Button
                      size="sm"
                      variant="outline"
                      onClick={() => updateTaskStatus(task.id, 'in-progress')}
                    >
                      Start
                    </Button>
                    <Button
                      size="sm"
                      variant="default"
                      onClick={() => updateTaskStatus(task.id, 'completed')}
                    >
                      Complete
                    </Button>
                  </>
                )}
                <Link to={`/task/${task.id}`}>
                  <Button size="sm" variant="ghost">
                    View Details
                  </Button>
                </Link>
              </div>
            </Card>
          ))}
        </div>
      )}

      {filteredTasks.length === 0 && !loading && (
        <div className="text-center py-12 glass rounded-lg">
          <p className="text-muted-foreground">No tasks found for the selected filter</p>
        </div>
      )}
    </div>
  );
}
