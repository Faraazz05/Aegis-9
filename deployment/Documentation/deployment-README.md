# Aegis-9 Deployment Guide

## Quick Start

### Prerequisites
- Docker & Docker Compose (for local development)
- Kubernetes 1.20+ (for production)
- kubectl configured
- IBM WatsonX credentials

### Local Development with Docker Compose

1. **Clone the repository**
   ```bash
   git clone https://github.com/aegis9/aegis9.git
   cd aegis9
   ```

2. **Create environment file**
   ```bash
   cp .env.example .env
   # Edit .env with your credentials
   ```

3. **Start services**
   ```bash
   docker-compose up -d
   ```

4. **Access the application**
   - Frontend: http://localhost:3000
   - Backend API: http://localhost:5000
   - Database: localhost:5432

### Production Deployment to Kubernetes

1. **Prerequisites**
   - EKS/AKS cluster running
   - kubectl access configured
   - Container registry credentials

2. **Create namespace and secrets**
   ```bash
   kubectl create namespace aegis9
   kubectl apply -f configmap.yaml
   kubectl apply -f code_engine_db.yaml
   ```

3. **Deploy application**
   ```bash
   chmod +x deploy.sh
   ./deploy.sh --environment production
   ```

4. **Verify deployment**
   ```bash
   kubectl get deployments -n aegis9
   kubectl get pods -n aegis9
   kubectl get services -n aegis9
   ```

## File Structure

- `Dockerfile` - Multi-stage Docker build
- `docker-compose.yml` - Local development environment
- `docker-compose.override.yml` - Override configs
- `deployment.yaml` - Kubernetes deployments
- `service.yaml` - Kubernetes services
- `ingress.yaml` - Ingress routing rules
- `configmap.yaml` - Configuration maps
- `code_engine.yaml` - IBM Code Engine specs
- `deploy.sh` - Deployment automation script

## CI/CD Pipeline

GitHub Actions workflows are located in `.github/workflows/`:

- `ci.yml` - Continuous Integration (linting, testing)
- `cd.yml` - Continuous Deployment
- `docker.yml` - Docker image build & push

## Monitoring

Access monitoring dashboards:
- Prometheus: http://localhost:9090
- Grafana: http://localhost:3001 (admin/admin)

## Troubleshooting

### Pod not starting
```bash
kubectl describe pod <pod-name> -n aegis9
kubectl logs <pod-name> -n aegis9
```

### Database connection issues
```bash
kubectl port-forward svc/postgres 5432:5432 -n aegis9
psql -h localhost -U user -d aegis9
```

### Rollback deployment
```bash
kubectl rollout undo deployment/aegis9-backend -n aegis9
```

## Documentation

- See `DEPLOYMENT_GUIDE.md` for detailed steps
- See `ARCHITECTURE.md` for system design
- Check `README.md` for development setup