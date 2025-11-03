/**
 * ErrorPage - Critical System Error (505)
 * Displayed when backend is unreachable or critical failure occurs
 */

import { useEffect, useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { AlertTriangle, RefreshCw } from 'lucide-react';
import { Button } from '@/components/ui/button';
import apiClient from '@/lib/api';

export default function ErrorPage() {
  const navigate = useNavigate();
  const [retryCount, setRetryCount] = useState(0);
  const [checking, setChecking] = useState(false);

  useEffect(() => {
    // Auto-retry every 10 seconds
    const interval = setInterval(checkBackend, 10000);
    return () => clearInterval(interval);
  }, [retryCount]);

  const checkBackend = async () => {
    setChecking(true);
    try {
      const isHealthy = await apiClient.checkHealth();
      if (isHealthy) {
        navigate('/');
      } else {
        setRetryCount((prev) => prev + 1);
      }
    } catch (error) {
      setRetryCount((prev) => prev + 1);
    } finally {
      setChecking(false);
    }
  };

  return (
    <div className="min-h-screen flex items-center justify-center p-4">
      <div className="glass rounded-lg p-8 max-w-md w-full text-center space-y-6">
        <div className="flex justify-center">
          <div className="w-20 h-20 rounded-full bg-alert/20 flex items-center justify-center">
            <AlertTriangle className="w-12 h-12 text-alert" />
          </div>
        </div>

        <div>
          <h1 className="text-4xl font-headers font-bold text-foreground mb-2">
            System Error
          </h1>
          <p className="text-muted-foreground">
            Critical backend error detected. The AEGIS-9 system is temporarily unavailable.
          </p>
        </div>

        <div className="glass rounded-lg p-4 bg-secondary/30">
          <p className="text-sm text-foreground mb-2">
            <span className="font-semibold">Error Code:</span> 505 - Backend Unreachable
          </p>
          <p className="text-sm text-muted-foreground">
            Retry attempts: {retryCount}
          </p>
        </div>

        <div className="space-y-3">
          <Button
            onClick={checkBackend}
            disabled={checking}
            className="w-full gap-2"
          >
            <RefreshCw className={`w-4 h-4 ${checking ? 'animate-spin' : ''}`} />
            {checking ? 'Checking...' : 'Retry Connection'}
          </Button>

          <Button
            variant="outline"
            onClick={() => navigate('/')}
            className="w-full"
          >
            Return to Dashboard
          </Button>
        </div>

        <p className="text-xs text-muted-foreground">
          Auto-retry in progress every 10 seconds
        </p>
      </div>
    </div>
  );
}
