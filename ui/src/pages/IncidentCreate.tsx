/**
 * Incident Create - New Incident Form
 * Create new incidents with AI-assisted SOP suggestions
 */

import { useState, useRef } from 'react';
import { useNavigate } from 'react-router-dom';
import { Button } from '@/components/ui/button';
import { Input } from '@/components/ui/input';
import { Textarea } from '@/components/ui/textarea';
import { MapPin, Upload, Mic, X } from 'lucide-react';
import { toast } from 'sonner';
import apiClient from '@/lib/api';
import config from '@/config/config';

declare global {
  interface Window {
    SpeechRecognition?: any;
    webkitSpeechRecognition?: any;
  }
}

export default function IncidentCreate() {
  const navigate = useNavigate();
  const fileInputRef = useRef<HTMLInputElement>(null);
  const [formData, setFormData] = useState({
    title: '',
    description: '',
    severity: 'medium',
    affectedPopulation: '',
    location: '',
    latitude: '',
    longitude: '',
  });
  const [files, setFiles] = useState<File[]>([]);
  const [isRecording, setIsRecording] = useState(false);
  const [suggestedSOPs, setSuggestedSOPs] = useState<any[]>([]);
  const [isSubmitting, setIsSubmitting] = useState(false);

  const handleGeolocate = () => {
    if ('geolocation' in navigator) {
      navigator.geolocation.getCurrentPosition(
        (position) => {
          setFormData((prev) => ({
            ...prev,
            latitude: position.coords.latitude.toString(),
            longitude: position.coords.longitude.toString(),
          }));
          toast.success('Location captured');
        },
        (error) => {
          toast.error('Failed to get location');
          console.error(error);
        }
      );
    } else {
      toast.error('Geolocation not supported');
    }
  };

  const handleSearchSOPs = async (title?: string, description?: string) => {
    const queryTitle = title ?? formData.title;
    const queryDesc = description ?? formData.description;

    if (!queryTitle && !queryDesc) return;

    try {
      const response = await apiClient.get<any>(
        `${config.endpoints.knowledgeSearch}?q=${encodeURIComponent(queryTitle + ' ' + queryDesc)}`
      );
      setSuggestedSOPs(response.results || response.data || []);
    } catch (error) {
      console.error('Failed to search SOPs:', error);
    }
  };

  const handleVoiceInput = () => {
    const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition;
    if (!SpeechRecognition) {
      toast.error('Voice recognition not supported in this browser');
      return;
    }

    const recognition = new SpeechRecognition();
    recognition.lang = 'en-US';
    recognition.interimResults = false;
    recognition.maxAlternatives = 1;

    recognition.onstart = () => {
      setIsRecording(true);
      toast.info('Listening... Speak now');
    };

    recognition.onresult = (event: any) => {
      const transcript = event.results[0][0].transcript;
      setFormData((prev) => {
        const updated = {
          ...prev,
          description: prev.description ? `${prev.description} ${transcript}` : transcript,
        };
        handleSearchSOPs(updated.title, updated.description);
        return updated;
      });
      toast.success('Voice input captured');
      setIsRecording(false);
    };

    recognition.onerror = (event: any) => {
      toast.error(`Voice input error: ${event.error}`);
      setIsRecording(false);
    };

    recognition.onend = () => {
      setIsRecording(false);
    };

    try {
      recognition.start();
    } catch (err) {
      setIsRecording(false);
      toast.error('Unable to start voice input');
    }
  };

  const handleFileUpload = (e: React.ChangeEvent<HTMLInputElement>) => {
    const selectedFiles = Array.from(e.target.files || []);
    setFiles((prev) => [...prev, ...selectedFiles]);
    toast.success(`${selectedFiles.length} file(s) uploaded`);
  };

  const removeFile = (index: number) => {
    setFiles((prev) => prev.filter((_, i) => i !== index));
  };

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setIsSubmitting(true);

    try {
      let payload: any = formData;
      let requestConfig: any = {};

      // If files are selected, send multipart/form-data
      if (files.length > 0) {
        const fd = new FormData();
        Object.entries(formData).forEach(([key, value]) => {
          fd.append(key, String(value ?? ''));
        });
        files.forEach((file) => fd.append('files', file));
        payload = fd;
        requestConfig.headers = { 'Content-Type': 'multipart/form-data' };
      }

      const response = await apiClient.post<any>(config.endpoints.incidents, {
        data: payload,
        ...requestConfig,
      });

      const incidentId =
        (response && (response.incidentId || response.id || response.data?.incidentId || response.data?.id)) ||
        `INC-${Date.now()}`;

      toast.success('Incident created successfully');

      // Navigate to Decision page
      navigate(`/incident/${incidentId}/decision`);
    } catch (error: any) {
      console.error('[IncidentCreate] Error creating incident:', error?.response?.data || error?.message || error);
      toast.warning('Backend unreachable. Proceeding with offline flow.');
      const fallbackId = `INC-${Date.now()}`;
      navigate(`/incident/${fallbackId}/decision`);
    } finally {
      setIsSubmitting(false);
    }
  };

  return (
    <div className="max-w-4xl mx-auto space-y-6 fade-in-up">
      <div>
        <h1 className="text-4xl font-headers font-bold text-foreground mb-2">
          Create New Incident
        </h1>
        <p className="text-muted-foreground">
          Report a new incident for AI-assisted triage and response
        </p>
      </div>

      <form onSubmit={handleSubmit} className="space-y-6">
        {/* Basic Information */}
        <div className="glass rounded-lg p-6 space-y-4">
          <h2 className="text-xl font-headers font-semibold text-foreground">
            Basic Information
          </h2>
        
          <div>
            <label className="block text-sm font-medium text-foreground mb-2">
              Incident Title *
            </label>
            <Input
              required
              value={formData.title}
              onChange={(e) => {
                setFormData({ ...formData, title: e.target.value });
                handleSearchSOPs(e.target.value, formData.description);
              }}
              placeholder="e.g., Power Outage - Downtown District"
            />
          </div>

          <div>
            <label className="block text-sm font-medium text-foreground mb-2">
              Description *
            </label>
            <Textarea
              required
              value={formData.description}
              onChange={(e) => {
                setFormData({ ...formData, description: e.target.value });
                handleSearchSOPs(formData.title, e.target.value);
              }}
              placeholder="Detailed description of the incident..."
              rows={4}
            />
          </div>

          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            <div>
              <label className="block text-sm font-medium text-foreground mb-2">
                Severity *
              </label>
              <select
                required
                value={formData.severity}
                onChange={(e) =>
                  setFormData({ ...formData, severity: e.target.value })
                }
                className="w-full px-3 py-2 rounded-lg bg-secondary border border-border text-foreground"
              >
                <option value="low">Low</option>
                <option value="medium">Medium</option>
                <option value="high">High</option>
                <option value="critical">Critical</option>
              </select>
            </div>

            <div>
              <label className="block text-sm font-medium text-foreground mb-2">
                Affected Population
              </label>
              <Input
                type="number"
                value={formData.affectedPopulation}
                onChange={(e) =>
                  setFormData({ ...formData, affectedPopulation: e.target.value })
                }
                placeholder="Estimated number of people affected"
              />
            </div>
          </div>
        </div>

        {/* Location */}
        <div className="glass rounded-lg p-6 space-y-4">
          <h2 className="text-xl font-headers font-semibold text-foreground">
            Location
          </h2>

          <div>
            <label className="block text-sm font-medium text-foreground mb-2">
              Address/Location
            </label>
            <Input
              value={formData.location}
              onChange={(e) =>
                setFormData({ ...formData, location: e.target.value })
              }
              placeholder="Street address or landmark"
            />
          </div>

          <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
            <div className="md:col-span-2 grid grid-cols-2 gap-4">
              <Input
                value={formData.latitude}
                onChange={(e) =>
                  setFormData({ ...formData, latitude: e.target.value })
                }
                placeholder="Latitude"
              />
              <Input
                value={formData.longitude}
                onChange={(e) =>
                  setFormData({ ...formData, longitude: e.target.value })
                }
                placeholder="Longitude"
              />
            </div>
            <Button
              type="button"
              variant="outline"
              onClick={handleGeolocate}
              className="gap-2"
            >
              <MapPin className="w-4 h-4" />
              Use Current Location
            </Button>
          </div>
        </div>

        {/* Files */}
        {files.length > 0 && (
          <div className="glass rounded-lg p-6 space-y-4">
            <h2 className="text-xl font-headers font-semibold text-foreground">
              Uploaded Files
            </h2>
            <div className="space-y-2">
              {files.map((file, index) => (
                <div
                  key={index}
                  className="flex items-center justify-between p-3 rounded-lg bg-secondary/50 border border-border"
                >
                  <span className="text-sm text-foreground">{file.name}</span>
                  <Button
                    type="button"
                    variant="ghost"
                    size="sm"
                    onClick={() => removeFile(index)}
                  >
                    <X className="w-4 h-4" />
                  </Button>
                </div>
              ))}
            </div>
          </div>
        )}

        {/* Suggested SOPs */}
        {suggestedSOPs.length > 0 && (
          <div className="glass rounded-lg p-6 space-y-4">
            <h2 className="text-xl font-headers font-semibold text-foreground">
              Suggested SOPs
            </h2>
            <div className="space-y-2">
              {suggestedSOPs.map((sop) => (
                <div
                  key={sop.id}
                  className="flex items-center justify-between p-3 rounded-lg bg-secondary/50 border border-border"
                >
                  <div>
                    <p className="font-medium text-foreground">{sop.title}</p>
                    <p className="text-sm text-muted-foreground">{sop.id}</p>
                  </div>
                  <span className="text-sm font-semibold text-accent">
                    {sop.relevance}% match
                  </span>
                </div>
              ))}
            </div>
          </div>
        )}

        {/* Actions */}
        <div className="flex items-center justify-between">
          <div className="flex items-center gap-2">
            <input
              ref={fileInputRef}
              type="file"
              multiple
              className="hidden"
              onChange={handleFileUpload}
            />
            <Button
              type="button"
              variant="outline"
              className="gap-2"
              onClick={handleVoiceInput}
              disabled={isRecording}
            >
              <Mic className={`w-4 h-4 ${isRecording ? 'animate-pulse text-destructive' : ''}`} />
              {isRecording ? 'Recording...' : 'Voice Input'}
            </Button>
            <Button
              type="button"
              variant="outline"
              className="gap-2"
              onClick={() => fileInputRef.current?.click()}
            >
              <Upload className="w-4 h-4" />
              Upload Files
            </Button>
          </div>

          <div className="flex items-center gap-2">
            <Button
              type="button"
              variant="outline"
              onClick={() => navigate('/incidents')}
            >
              Cancel
            </Button>
            <Button type="submit" disabled={isSubmitting}>
              {isSubmitting ? 'Creating...' : 'Create Incident'}
            </Button>
          </div>
        </div>
      </form>
    </div>
  );
}
