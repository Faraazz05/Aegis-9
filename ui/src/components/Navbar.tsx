/**
 * Navigation Bar Component
 * Top navigation with backend status indicator
 */

import { Link, useLocation } from 'react-router-dom';
import { Activity, Database, Users, FileText, Shield } from 'lucide-react';
import { useEffect, useState } from 'react';
import apiClient from '@/lib/api';

export default function Navbar() {
  const location = useLocation();
  const [backendStatus, setBackendStatus] = useState<'online' | 'offline' | 'checking'>('checking');

  useEffect(() => {
    const checkBackend = async () => {
      const isHealthy = await apiClient.checkHealth();
      setBackendStatus(isHealthy ? 'online' : 'offline');
    };

    checkBackend();
    const interval = setInterval(checkBackend, 30000); // Check every 30s

    return () => clearInterval(interval);
  }, []);

  const navLinks = [
    { path: '/dashboard', label: 'Dashboard', icon: Activity },
    { path: '/incidents', label: 'Incidents', icon: Database },
    { path: '/agents', label: 'Agents', icon: Users },
    { path: '/analytics', label: 'Analytics', icon: FileText },
    { path: '/about', label: 'About', icon: Shield },
  ];

  const statusConfig = {
    online: { color: 'bg-accent', label: 'Backend Online' },
    offline: { color: 'bg-destructive', label: 'Backend Offline' },
    checking: { color: 'bg-warning', label: 'Checking...' },
  };

  const status = statusConfig[backendStatus];

  return (
    <nav className="glass border-b border-border/50">
      <div className="container mx-auto px-6 py-4">
        <div className="flex items-center justify-between">
          {/* Logo */}
          <Link to="/" className="flex items-center gap-3 group">
            <div className="w-10 h-10 rounded-lg bg-primary/20 border border-primary/40 flex items-center justify-center group-hover:bg-primary/30 transition-all">
              <img src="/img/aegis9_logo.jpg" alt="AEGIS-9" className="w-6 h-6" />
            </div>
            <div>
              <h1 className="text-xl font-headers font-bold text-foreground">
                AEGIS-9
              </h1>
              <p className="text-xs text-muted-foreground">
                NeuroGlass Console
              </p>
            </div>
          </Link>

          {/* Navigation Links */}
          <div className="flex items-center gap-1">
            {navLinks.map(({ path, label, icon: Icon }) => {
              const isActive = location.pathname === path;
              return (
                <Link
                  key={path}
                  to={path}
                  className={`flex items-center gap-2 px-4 py-2 rounded-lg transition-all ${
                    isActive
                      ? 'bg-primary/20 text-primary border border-primary/40'
                      : 'text-muted-foreground hover:text-foreground hover:bg-secondary/50'
                  }`}
                >
                  <Icon className="w-4 h-4" />
                  <span className="text-sm font-medium">{label}</span>
                </Link>
              );
            })}
          </div>

          {/* Backend Status */}
          <div className="flex items-center gap-2 px-3 py-1.5 rounded-full bg-secondary/50 border border-border">
            <div
              className={`w-2 h-2 rounded-full ${status.color} ${
                backendStatus === 'online' ? 'animate-pulse' : ''
              }`}
            />
            <span className="text-xs font-medium text-muted-foreground">
              {status.label}
            </span>
          </div>
        </div>
      </div>
    </nav>
  );
}
