/**
 * Footer Component
 * Credits and system info
 */

import config from '@/config/config';

export default function Footer() {
  return (
    <footer className="glass border-t border-border/50 mt-auto">
      <div className="container mx-auto px-6 py-4">
        <div className="flex items-center justify-between text-sm text-muted-foreground">
          <p>
            © 2025{' '}
            <span className="font-semibold text-foreground">Mohd Faraz</span>
            {' '} | {' '}
            <span className="font-semibold text-foreground">AEGIS-9</span>
            {' '} | Powered by{' '}
            <a
              href="https://www.ibm.com/cloud"
              target="_blank"
              rel="noopener noreferrer"
              className="font-semibold text-primary hover:text-accent transition-colors"
            >
              IBM Cloud
            </a>
          </p>

          <div className="flex items-center gap-4">
            <span className="text-xs">
              {config.app.name} v{config.app.version}
            </span>
            <a
              href="https://github.com/mohdfaraz"
              target="_blank"
              rel="noopener noreferrer"
              className="hover:text-primary transition-colors"
            >
              GitHub
            </a>
            <a
              href="https://linkedin.com/in/mohdfaraz"
              target="_blank"
              rel="noopener noreferrer"
              className="hover:text-primary transition-colors"
            >
              LinkedIn
            </a>
          </div>
        </div>
      </div>
    </footer>
  );
}
