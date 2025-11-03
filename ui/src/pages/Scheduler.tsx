/**
 * Scheduler - Crew and Time Coordinator
 * Calendar-based crew allocation and availability management
 */

import { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import { Users, Clock, MapPin, Phone } from 'lucide-react';
import { Button } from '@/components/ui/button';
import { Card } from '@/components/ui/card';
import { Badge } from '@/components/ui/badge';
import config from '@/config/config';
import apiClient from '@/lib/api';

interface Crew {
  id: string;
  name: string;
  skills: string[];
  available: boolean;
  location: string;
  contact: string;
  currentTask?: string;
  travelTime?: number;
}

export default function Scheduler() {
  const [crews, setCrews] = useState<Crew[]>([]);
  const [loading, setLoading] = useState(true);
  const [selectedSkill, setSelectedSkill] = useState<string>('all');

  useEffect(() => {
    loadCrews();
  }, []);

  const loadCrews = async () => {
    try {
      setLoading(true);
      // TODO: Integrate with IBM watsonx for intelligent crew scheduling
      const response = await apiClient.get<any>(config.endpoints.crewsAvailable);
      setCrews(response.crews || response.data || []);
    } catch (error) {
      console.error('[Scheduler] Failed to load crews:', error);
    } finally {
      setLoading(false);
    }
  };

  const calculateTravelTime = async (crewId: string, destination: string) => {
  try {
    const response = await apiClient.post<{ data: { travelTime: number } }>(config.endpoints.langflowTravelTime, {
      crewId,
      destination,
    });
    return response.data?.travelTime || null;
  } catch (error) {
    console.error('[Scheduler] LangFlow travel time error:', error);
    return null;
  }
};

  const allSkills = Array.from(new Set(crews.flatMap(crew => crew.skills)));
  const filteredCrews = crews.filter(crew =>
    selectedSkill === 'all' || crew.skills.includes(selectedSkill)
  );

  return (
    <div className="space-y-6 fade-in-up">
      {/* Header */}
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-4xl font-headers font-bold text-foreground mb-2">
            Scheduler - Crew Coordination
          </h1>
          <p className="text-muted-foreground">
            Manage crew availability and assignments
          </p>
        </div>

        <div className="flex gap-2">
          <Button className="gap-2">
            <Users className="w-4 h-4" />
            Request Crew
          </Button>
          <Link to="/planner">
            <Button variant="outline">
              Continue to Planner
            </Button>
          </Link>
        </div>
      </div>

      {/* Skill Filter */}
      <div className="flex items-center gap-2 overflow-x-auto pb-2">
        <Button
          variant={selectedSkill === 'all' ? 'default' : 'outline'}
          size="sm"
          onClick={() => setSelectedSkill('all')}
        >
          All Skills
        </Button>
        {allSkills.map((skill) => (
          <Button
            key={skill}
            variant={selectedSkill === skill ? 'default' : 'outline'}
            size="sm"
            onClick={() => setSelectedSkill(skill)}
          >
            {skill}
          </Button>
        ))}
      </div>

      {/* Crews Grid */}
      {loading ? (
        <div className="text-center py-12">
          <p className="text-muted-foreground">Loading crews...</p>
        </div>
      ) : (
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
          {filteredCrews.map((crew) => (
            <Card key={crew.id} className="glass p-6">
              <div className="flex items-start justify-between mb-4">
                <div>
                  <h3 className="text-lg font-headers font-semibold text-foreground mb-1">
                    {crew.name}
                  </h3>
                  <Badge variant={crew.available ? 'default' : 'secondary'}>
                    {crew.available ? 'Available' : 'Busy'}
                  </Badge>
                </div>
                <Users className="w-6 h-6 text-primary" />
              </div>

              <div className="space-y-3 mb-4">
                <div className="flex items-center gap-2 text-sm text-muted-foreground">
                  <MapPin className="w-4 h-4" />
                  <span>{crew.location}</span>
                </div>
                <div className="flex items-center gap-2 text-sm text-muted-foreground">
                  <Phone className="w-4 h-4" />
                  <span>{crew.contact}</span>
                </div>
                {crew.travelTime && (
                  <div className="flex items-center gap-2 text-sm text-muted-foreground">
                    <Clock className="w-4 h-4" />
                    <span>{crew.travelTime} min travel</span>
                  </div>
                )}
              </div>

              <div className="flex flex-wrap gap-1 mb-4">
                {crew.skills.map((skill) => (
                  <Badge key={skill} variant="outline" className="text-xs">
                    {skill}
                  </Badge>
                ))}
              </div>

              {crew.currentTask && (
                <p className="text-xs text-muted-foreground mb-4">
                  Current: {crew.currentTask}
                </p>
              )}

              <div className="flex gap-2">
                <Button size="sm" variant="outline" className="flex-1">
                  View Schedule
                </Button>
                <Button size="sm" disabled={!crew.available} className="flex-1">
                  Assign
                </Button>
              </div>
            </Card>
          ))}
        </div>
      )}

      {filteredCrews.length === 0 && !loading && (
        <div className="text-center py-12 glass rounded-lg">
          <p className="text-muted-foreground">No crews found with the selected skill</p>
        </div>
      )}
    </div>
  );
}
