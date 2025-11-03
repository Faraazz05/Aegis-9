/**
 * Incident Detail - Full Lifecycle View
 * Complete incident information and timeline
 */

import { useEffect, useState } from 'react';
import { useParams, Link } from 'react-router-dom';
import { Button } from '@/components/ui/button';
import {
  Download,
  AlertTriangle,
  Clock,
  Users,
  CheckCircle,
  Volume2,
} from 'lucide-react';
import config from '@/config/config';
import apiClient from '@/lib/api';

export default function IncidentDetail() {
  const { id } = useParams();
  const [incident, setIncident] = useState<any>(null);
  const [timeline, setTimeline] = useState<any[]>([]);
  const [crews, setCrews] = useState<any[]>([]);
  const [isPlayingAudio, setIsPlayingAudio] = useState(false);

  useEffect(() => {
    loadIncidentData();
  }, [id]);

  const loadIncidentData = async () => {
    try {
      const [incidentData, crewsData, auditData] = await Promise.all([
        apiClient.get<any>(config.endpoints.incidentById(id!)),
        apiClient.get<any>(config.endpoints.incidentCrews(id!)),
        apiClient.get<any>(config.endpoints.auditReport(id!)),
      ]);

      setIncident(incidentData.incident || incidentData.data || incidentData);
      setTimeline(auditData.timeline || auditData.logs || auditData.data || []);
      setCrews(crewsData.crews || crewsData.agents || crewsData.data || []);
    } catch (error) {
      console.error('[IncidentDetail] Failed to load data:', error);
    }
  };

  const playIncidentAudio = async () => {
    if (!id) return;

    setIsPlayingAudio(true);
    try {
      const response = await apiClient.get(config.endpoints.voiceIncident(id), {
        responseType: 'blob',
      });

      const audioUrl = URL.createObjectURL(response as Blob);
      const audio = new Audio(audioUrl);

      audio.onended = () => {
        setIsPlayingAudio(false);
        URL.revokeObjectURL(audioUrl);
      };

      audio.onerror = () => {
        setIsPlayingAudio(false);
        URL.revokeObjectURL(audioUrl);
        console.error('Failed to play incident audio');
      };

      await audio.play();
    } catch (error) {
      console.error('[IncidentDetail] Failed to play incident audio:', error);
      setIsPlayingAudio(false);
    }
  };

  if (!incident) {
    return (
      <div className="flex items-center justify-center min-h-[400px]">
        <div className="text-center">
          <p className="text-muted-foreground">Loading incident details...</p>
        </div>
      </div>
    );
  }

  const severityColors = {
    critical: 'destructive',
    high: 'warning',
    medium: 'info',
    low: 'muted',
  };

  return (
    <div className="space-y-6 fade-in-up">
      {/* Header */}
      <div className="glass rounded-lg p-6">
          <div className="flex items-start justify-between mb-4">
            <div className="flex items-start gap-4">
              <div className="w-12 h-12 rounded-lg bg-destructive/20 border border-destructive/40 flex items-center justify-center">
                <AlertTriangle className="w-6 h-6 text-destructive" />
              </div>
              <div>
                <div className="flex items-center gap-3 mb-2">
                  <h1 className="text-3xl font-headers font-bold text-foreground">
                    {incident.title}
                  </h1>
                  <span
                    className={`px-3 py-1 text-xs font-semibold rounded-full uppercase bg-${
                      severityColors[incident.severity as keyof typeof severityColors]
                    }/20 text-${severityColors[incident.severity as keyof typeof severityColors]}`}
                  >
                    {incident.severity}
                  </span>
                </div>
                <p className="text-sm text-muted-foreground mb-3">
                  Incident ID: {incident.id}
                </p>
                <p className="text-foreground">{incident.description}</p>
              </div>
            </div>

            <div className="flex gap-2">
              <Button
                variant="outline"
                onClick={playIncidentAudio}
                disabled={isPlayingAudio}
                className="gap-2"
              >
                <Volume2 className="w-4 h-4" />
                {isPlayingAudio ? 'Playing...' : 'Listen Summary'}
              </Button>
              <Button className="gap-2">
                <Download className="w-4 h-4" />
                Export Report
              </Button>
              <Link to={`/incident/${id}/approval`}>
                <Button>
                  Continue to Approval
                </Button>
              </Link>
            </div>
          </div>

        <div className="grid grid-cols-1 md:grid-cols-4 gap-4 mt-6">
          <div className="flex items-center gap-3">
            <Clock className="w-5 h-5 text-muted-foreground" />
            <div>
              <p className="text-xs text-muted-foreground">Created</p>
              <p className="text-sm font-medium text-foreground">
                {incident.createdAt}
              </p>
            </div>
          </div>
          <div className="flex items-center gap-3">
            <Users className="w-5 h-5 text-muted-foreground" />
            <div>
              <p className="text-xs text-muted-foreground">Affected</p>
              <p className="text-sm font-medium text-foreground">
                {incident.affectedPopulation.toLocaleString()} people
              </p>
            </div>
          </div>
          <div className="flex items-center gap-3">
            <CheckCircle className="w-5 h-5 text-muted-foreground" />
            <div>
              <p className="text-xs text-muted-foreground">Status</p>
              <p className="text-sm font-medium text-foreground">
                {incident.status}
              </p>
            </div>
          </div>
          <div className="flex items-center gap-3">
            <AlertTriangle className="w-5 h-5 text-muted-foreground" />
            <div>
              <p className="text-xs text-muted-foreground">Location</p>
              <p className="text-sm font-medium text-foreground">
                {incident.location}
              </p>
            </div>
          </div>
        </div>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        {/* Timeline */}
        <div className="glass rounded-lg p-6">
          <h2 className="text-xl font-headers font-semibold text-foreground mb-4">
            Response Timeline
          </h2>
          <div className="space-y-4">
            {timeline.map((event, index) => (
              <div key={index} className="flex gap-4">
                <div className="flex flex-col items-center">
                  <div className="w-3 h-3 rounded-full bg-primary" />
                  {index < timeline.length - 1 && (
                    <div className="w-0.5 h-full bg-border mt-2" />
                  )}
                </div>
                <div className="flex-1 pb-4">
                  <div className="flex items-center justify-between mb-1">
                    <p className="font-medium text-foreground text-sm">
                      {event.agent}
                    </p>
                    <p className="text-xs text-muted-foreground">
                      {event.timestamp}
                    </p>
                  </div>
                  <p className="text-sm text-muted-foreground">
                    {event.action}
                  </p>
                </div>
              </div>
            ))}
          </div>
        </div>

        {/* Assigned Crews */}
        <div className="glass rounded-lg p-6">
          <h2 className="text-xl font-headers font-semibold text-foreground mb-4">
            Assigned Crews
          </h2>
          <div className="space-y-3">
            {crews.map((crew) => (
              <div
                key={crew.id}
                className="p-4 rounded-lg bg-secondary/30 border border-border"
              >
                <div className="flex items-center justify-between mb-2">
                  <h3 className="font-medium text-foreground">{crew.name}</h3>
                  <span className="text-xs text-accent font-semibold">
                    ETA: {crew.eta}
                  </span>
                </div>
                <div className="text-sm text-muted-foreground space-y-1">
                  <p>
                    <span className="font-medium">Members:</span> {crew.members}
                  </p>
                  <p>
                    <span className="font-medium">Skills:</span>{' '}
                    {crew.skills.join(', ')}
                  </p>
                  <p>
                    <span className="font-medium">Contact:</span>{' '}
                    <a
                      href={`tel:${crew.contact}`}
                      className="text-primary hover:underline"
                    >
                      {crew.contact}
                    </a>
                  </p>
                </div>
              </div>
            ))}
          </div>
        </div>
      </div>
    </div>
  );
}

