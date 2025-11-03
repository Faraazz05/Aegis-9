/**
 * About Page - Project Information
 * Creator credits, tech stack, and mission
 */

import { Shield, Zap, Database, Brain } from 'lucide-react';
import { Button } from '@/components/ui/button';
import config from '@/config/config';

export default function About() {
  const features = [
    {
      icon: Shield,
      title: 'Multi-Agent Orchestration',
      description:
        '7 specialized AI agents working in harmony to manage disaster response workflows.',
      color: '#0F62FE',
    },
    {
      icon: Brain,
      title: 'Explainable AI Governance',
      description:
        'Governor agent provides transparent, human-readable AI decisions with compliance tracking.',
      color: '#26E39F',
    },
    {
      icon: Zap,
      title: 'Real-time Coordination',
      description:
        'Socket.IO powered live updates across crew dispatch, inventory, and audit systems.',
      color: '#58A6FF',
    },
    {
      icon: Database,
      title: 'Enterprise Integration',
      description:
        'Built on IBM watsonx Orchestrate with ElevenLabs voice synthesis for seamless operations.',
      color: '#FFD166',
    },
  ];

  const techStack = [
    'React + TypeScript',
    'Tailwind CSS',
    'Socket.IO',
    'Chart.js',
    'D3.js',
    'Framer Motion',
    'IBM watsonx Orchestrate',
    'ElevenLabs Voice AI',
    'Flask Backend',
    'SQLite Database',
  ];

  return (
    <div className="max-w-5xl mx-auto space-y-12 fade-in-up">
      {/* Hero */}
      <div className="text-center space-y-4">
        <div className="w-20 h-20 rounded-2xl bg-primary/20 border border-primary/40 flex items-center justify-center mx-auto mb-6">
          <Shield className="w-10 h-10 text-primary" />
        </div>
        <h1 className="text-5xl font-headers font-bold text-foreground">
          AEGIS-9
        </h1>
        <p className="text-xl text-muted-foreground max-w-2xl mx-auto">
          NeuroGlass Command Console for Next-Generation Disaster Response
        </p>
      </div>

      {/* Mission */}
      <div className="glass rounded-lg p-8">
        <h2 className="text-2xl font-headers font-bold text-foreground mb-4">
          Mission
        </h2>
        <p className="text-foreground leading-relaxed mb-4">
          AEGIS-9 revolutionizes disaster response coordination through intelligent
          multi-agent orchestration. Our system leverages cutting-edge AI to
          automate incident triage, crew scheduling, inventory management, and
          compliance auditing - reducing response times from hours to minutes.
        </p>
        <p className="text-muted-foreground leading-relaxed">
          Built for the IBM watsonx Hackathon, AEGIS-9 demonstrates how explainable
          AI and real-time orchestration can save lives during critical emergencies
          like power outages, natural disasters, and infrastructure failures.
        </p>
      </div>

      {/* Features */}
      <div>
        <h2 className="text-2xl font-headers font-bold text-foreground mb-6 text-center">
          Core Capabilities
        </h2>
        <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
          {features.map((feature, index) => (
            <div key={index} className="glass-hover rounded-lg p-6">
              <div
                className="w-12 h-12 rounded-lg flex items-center justify-center mb-4"
                style={{
                  backgroundColor: `${feature.color}20`,
                  border: `1px solid ${feature.color}40`,
                }}
              >
                <feature.icon className="w-6 h-6" style={{ color: feature.color }} />
              </div>
              <h3 className="text-lg font-headers font-semibold text-foreground mb-2">
                {feature.title}
              </h3>
              <p className="text-sm text-muted-foreground leading-relaxed">
                {feature.description}
              </p>
            </div>
          ))}
        </div>
      </div>

      {/* Tech Stack */}
      <div className="glass rounded-lg p-8">
        <h2 className="text-2xl font-headers font-bold text-foreground mb-6 text-center">
          Technology Stack
        </h2>
        <div className="flex flex-wrap gap-3 justify-center">
          {techStack.map((tech, index) => (
            <span
              key={index}
              className="px-4 py-2 rounded-full bg-primary/10 border border-primary/30 text-foreground text-sm font-medium"
            >
              {tech}
            </span>
          ))}
        </div>
      </div>

      {/* Creator */}
      <div className="glass rounded-lg p-8 text-center">
        <h2 className="text-2xl font-headers font-bold text-foreground mb-4">
          Created By
        </h2>
        <p className="text-lg font-semibold text-foreground mb-2">Mohd Faraz</p>
        <p className="text-sm text-muted-foreground mb-6">
          Built for IBM watsonx Hackathon 2025
        </p>

        <div className="flex items-center justify-center gap-3">
          <Button variant="outline" asChild>
            <a
              href="https://github.com/mohdfaraz"
              target="_blank"
              rel="noopener noreferrer"
            >
              GitHub
            </a>
          </Button>
          <Button variant="outline" asChild>
            <a
              href="https://linkedin.com/in/mohdfaraz"
              target="_blank"
              rel="noopener noreferrer"
            >
              LinkedIn
            </a>
          </Button>
          <Button variant="outline" asChild>
            <a
              href="https://medium.com/@mohdfaraz"
              target="_blank"
              rel="noopener noreferrer"
            >
              Medium
            </a>
          </Button>
        </div>
      </div>

      {/* Version Info */}
      <div className="text-center text-sm text-muted-foreground">
        <p>
          {config.app.name} v{config.app.version} • {config.app.license} License
        </p>
        <p className="mt-2">
          Powered by IBM watsonx Orchestrate + ElevenLabs Voice AI
        </p>
      </div>
    </div>
  );
}
