# Aegis-9 Comprehensive Deployment Guide

## Table of Contents
1. [Overview](#overview)
2. [Local Development Setup](#local-development-setup)
3. [Docker Deployment](#docker-deployment)
4. [Kubernetes Deployment](#kubernetes-deployment)
5. [IBM Cloud Code Engine](#ibm-cloud-code-engine)
6. [CI/CD Pipeline Setup](#cicd-pipeline-setup)
7. [Database Setup](#database-setup)
8. [Monitoring & Logging](#monitoring--logging)
9. [Scaling & Performance](#scaling--performance)
10. [Troubleshooting](#troubleshooting)

## Overview

Aegis-9 is deployed across multiple platforms:
- **Local**: Docker Compose
- **Development**: Kubernetes
- **Production**: IBM Cloud Code Engine + EKS/AKS

## Local Development Setup

### 1. Environment Setup
```bash
# Clone repository
git clone https://github.com/aegis9/aegis9.git
cd aegis9

# Copy environment files
cp .env.example .env
cp backend/.env.example backend/.env
cp ui/.env.example ui/.env

# Edit with your credentials
vim .env
```

### 2. Start with Docker Compose
```bash
# Build images
docker-compose build

# Start services
docker-compose up -d

# Verify services
docker-compose ps

# View logs
docker-compose logs -f
```

### 3. Initialize Database
```bash
# Run migrations
docker-compose exec backend python -m alembic upgrade head

# Seed sample data
docker-compose exec db psql -U aegis9user -d aegis9_dev < data/seed_data.sql
```

## Docker Deployment

### Multi-stage Build

The Dockerfile uses three stages:

**Stage 1: Backend Builder**
- Python 3.11 image
- Installs dependencies from requirements.txt
- Copies backend code

**Stage 2: Frontend Builder**
- Node 18 image
- Installs npm dependencies
- Builds React application

**Stage 3: Production Image**
- Slim Python 3.11 base
- Copies built artifacts from stages 1 & 2
- Non-root user (UID 1000)
- Health checks configured

### Building Images

```bash
# Build all images
docker-compose build

# Build specific service
docker-compose build backend

# Build with specific tag
docker build -t aegis9/backend:v1.0 -f Dockerfile --target backend-builder .
```

### Running with Overrides

```bash
# Start with monitoring stack
docker-compose -f docker-compose.yml -f docker-compose.override.yml up -d

# Access Grafana
open http://localhost:3001
```

## Kubernetes Deployment

### Prerequisites
- Kubernetes 1.20+
- kubectl configured
- Container registry access
- PV provisioner (for databases)

### Namespace & Secrets

```bash
# Create namespace
kubectl create namespace aegis9

# Create secrets from local files
kubectl create secret generic database-config \
  --from-literal=url="postgresql://user:pass@db:5432/aegis9" \
  -n aegis9

kubectl create secret generic watsonx-credentials \
  --from-literal=api-key="YOUR_API_KEY" \
  -n aegis9
```

### Deploy Application

```bash
# Apply configurations
kubectl apply -f configmap.yaml -n aegis9
kubectl apply -f code_engine_db.yaml -n aegis9

# Deploy containers
kubectl apply -f deployment.yaml -n aegis9
kubectl apply -f service.yaml -n aegis9
kubectl apply -f ingress.yaml -n aegis9

# Verify deployment
kubectl get pods -n aegis9
kubectl get services -n aegis9
```

### Monitoring Rollout

```bash
# Watch backend rollout
kubectl rollout status deployment/aegis9-backend -n aegis9

# Watch frontend rollout
kubectl rollout status deployment/aegis9-frontend -n aegis9

# View pod logs
kubectl logs -f deployment/aegis9-backend -n aegis9
```

## IBM Cloud Code Engine

### Prerequisites
- IBM Cloud CLI installed
- Code Engine project created
- Container registry configured

### Deploy Application

```bash
# Login to IBM Cloud
ibmcloud login
ibmcloud target -g default

# Deploy with YAML
ibmcloud ce app create --name aegis9-app --yaml code_engine.yaml

# Deploy database
ibmcloud ce app create --name aegis9-db --yaml code_engine_db.yaml

# Create job for migrations
ibmcloud ce job create --name aegis9-migrate --yaml code_engine_db.yaml
```

### Access Application

```bash
# Get application URL
ibmcloud ce app get -n aegis9-app

# View logs
ibmcloud ce app logs -n aegis9-app --follow
```

## CI/CD Pipeline Setup

### GitHub Actions Workflows

#### 1. CI Pipeline (.github/workflows/ci.yml)
- Python linting (flake8, black, pylint)
- Backend unit tests
- Frontend unit tests
- Build validation

#### 2. CD Pipeline (.github/workflows/cd.yml)
- Deploy to staging
- Smoke tests
- Deploy to production
- Health checks
- Automated rollback on failure

#### 3. Docker Pipeline (.github/workflows/docker.yml)
- Build backend image
- Build frontend image
- Security scanning (Trivy)
- Push to registry

### Configure Secrets

```bash
# Add to GitHub repository settings
WATSONX_API_KEY=your-key
AWS_ACCESS_KEY_ID=your-id
AWS_SECRET_ACCESS_KEY=your-key
IBM_CONTAINER_REGISTRY_KEY=your-key
SLACK_WEBHOOK_URL=your-webhook
```

## Database Setup

### PostgreSQL Initialization

```bash
# Create database
createdb aegis9_prod

# Apply schema
psql aegis9_prod < data/schema.sql

# Seed data
psql aegis9_prod < data/seed_data.sql

# Verify tables
psql aegis9_prod -c "\dt"
```

### Migration Management

```bash
# Create new migration
alembic revision --autogenerate -m "Add new table"

# Apply migrations
alembic upgrade head

# Rollback migration
alembic downgrade -1
```

## Monitoring & Logging

### Prometheus Metrics

Access at: http://localhost:9090

Configured scrapes:
- Backend API metrics
- Kubernetes metrics
- PostgreSQL exporter

### Grafana Dashboards

Access at: http://localhost:3001 (admin/admin)

Dashboards available:
- System overview
- API performance
- Pod metrics
- Database metrics

### Log Aggregation

Logs are stored in:
- Docker: `/var/lib/docker/containers/`
- Kubernetes: `kubectl logs <pod>`
- JSON format: `/var/log/aegis9/*.log`

## Scaling & Performance

### Horizontal Pod Autoscaling

```bash
# Apply HPA
kubectl apply -f - <<EOF
apiVersion: autoscaling/v2
kind: HorizontalPodAutoscaler
metadata:
  name: aegis9-backend-hpa
  namespace: aegis9
spec:
  scaleTargetRef:
    apiVersion: apps/v1
    kind: Deployment
    name: aegis9-backend
  minReplicas: 2
  maxReplicas: 10
  metrics:
  - type: Resource
    resource:
      name: cpu
      target:
        type: Utilization
        averageUtilization: 80
EOF
```

### Resource Optimization

Backend:
- Requests: 250m CPU, 256Mi memory
- Limits: 500m CPU, 512Mi memory

Frontend:
- Requests: 100m CPU, 128Mi memory
- Limits: 200m CPU, 256Mi memory

## Troubleshooting

### Pod CrashLoopBackOff

```bash
# Check pod status
kubectl describe pod <pod-name> -n aegis9

# View logs
kubectl logs <pod-name> -n aegis9

# Previous logs if crashed
kubectl logs <pod-name> -n aegis9 --previous
```

### Database Connection Issues

```bash
# Test connection
kubectl run -it --rm debug --image=postgres:15 --restart=Never -- \
  psql -h postgres.aegis9 -U user -d aegis9_prod -c "SELECT 1;"

# Port forward for local testing
kubectl port-forward svc/postgres 5432:5432 -n aegis9
psql -h localhost -U user -d aegis9_prod
```

### Network Issues

```bash
# Check service DNS
kubectl exec -it <pod-name> -n aegis9 -- nslookup aegis9-backend-service

# Test service connectivity
kubectl exec -it <pod-name> -n aegis9 -- curl http://aegis9-backend-service:80/health
```

## Support & Resources

- Documentation: `/docs`
- Agent Specifications: `/config/agents/`
- Implementation Guide: `Aegis-9-Implementation-Guide.pdf`
- API Reference: `https://api.aegis9.example.com/docs`