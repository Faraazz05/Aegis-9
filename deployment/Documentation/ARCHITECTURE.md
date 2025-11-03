# Aegis-9 System & Deployment Architecture

## System Overview

Aegis-9 is a **multi-agent orchestration platform** for disaster response and emergency management, built on IBM watsonx with a modern microservices architecture.

```
┌─────────────────────────────────────────────────────────────┐
│                     User Interface (React)                   │
│                    Port: 3000 / HTTPS                        │
└────────────────────────┬────────────────────────────────────┘
                         │
         ┌───────────────┴────────────────┐
         │                                │
┌────────▼─────────────┐      ┌──────────▼──────────┐
│  Backend API (Flask) │      │  Static Assets      │
│    Port: 5000        │      │  (nginx/cdn)        │
└────────┬─────────────┘      └─────────────────────┘
         │
         ├──────────────────┬──────────────────┐
         │                  │                  │
    ┌────▼────┐   ┌────────▼────┐   ┌────────▼──────┐
    │Database │   │  WatsonX    │   │   Redis       │
    │PostgreSQL   │ Orchestrator│   │  Cache/Queue  │
    └─────────┘   └─────────────┘   └───────────────┘
```

## Component Architecture

### 1. Frontend Layer

**Technology**: React 18, TypeScript, Redux

**Responsibilities**:

- Real-time incident dashboard
- Work order management interface
- Resource allocation UI
- Agent interaction console
- Real-time notifications

**Deployment**:

- Docker container
- Kubernetes Deployment
- CDN for static assets

### 2. Backend API Layer

**Technology**: Flask, SQLAlchemy, RESTful API

**Endpoints**:

- `/api/incidents` - Incident management
- `/api/work-orders` - Work order operations
- `/api/resources` - Resource management
- `/api/agents` - Agent orchestration
- `/api/audit` - Audit trail

**Deployment**:

- Docker container
- Kubernetes Deployment (3 replicas)
- Horizontal Pod Autoscaler

### 3. Data Layer

**Technology**: PostgreSQL, Redis

**PostgreSQL Tables**:

- `incidents` - Incident records
- `work_orders` - Task assignments
- `resources` - Asset inventory
- `audit_logs` - System audit trail
- `alerts` - Alert queue
- `agent_decisions` - AI decision logs

**Redis Usage**:

- Session cache (TTL: 3600s)
- Work queue processing
- Real-time notifications
- Rate limiting cache

### 4. Agent Orchestration Layer

**Technology**: IBM watsonx

**Agents**:

1. **Orchestrator Agent**
   - Decision making
   - Workflow coordination
   - Resource optimization

2. **Sentinel Agent**
   - Real-time monitoring
   - Anomaly detection
   - Alert routing

3. **Planner Agent**
   - Work order generation
   - Procedure planning
   - Resource forecasting

4. **Scheduler Agent**
   - Crew assignment
   - Equipment reservation
   - SLA compliance

5. **Auditor Agent**
   - Compliance tracking
   - Decision logging
   - Report generation

## Deployment Architecture

### Local Development

```
┌─────────────────────────────────────────┐
│   Docker Compose Environment             │
├─────────────────────────────────────────┤
│ Container: Frontend    (Port 3000)       │
│ Container: Backend     (Port 5000)       │
│ Container: PostgreSQL  (Port 5432)       │
│ Container: Redis       (Port 6379)       │
│ Container: Prometheus  (Port 9090)       │
│ Container: Grafana     (Port 3001)       │
└─────────────────────────────────────────┘
```

### Kubernetes (Development/Staging)

```
┌──────────────────────────────────────────────────────┐
│              Kubernetes Cluster                      │
├──────────────────────────────────────────────────────┤
│                                                      │
│  ┌─────────────────────────────────────────┐        │
│  │        Namespace: aegis9                │        │
│  ├─────────────────────────────────────────┤        │
│  │ Deployments:                            │        │
│  │  - aegis9-backend (3 replicas)         │        │
│  │  - aegis9-frontend (2 replicas)        │        │
│  │  - aegis9-orchestrator (1 replica)     │        │
│  │                                         │        │
│  │ StatefulSets:                           │        │
│  │  - postgres (1 replica)                │        │
│  │  - redis (1 replica)                   │        │
│  │                                         │        │
│  │ Services:                               │        │
│  │  - ClusterIP for internal services     │        │
│  │  - LoadBalancer for external access    │        │
│  │                                         │        │
│  │ Ingress:                                │        │
│  │  - nginx ingress controller             │        │
│  │  - TLS termination                      │        │
│  │  - Path-based routing                   │        │
│  └─────────────────────────────────────────┘        │
│                                                      │
│  ┌─────────────────────────────────────────┐        │
│  │        Monitoring Stack                 │        │
│  ├─────────────────────────────────────────┤        │
│  │  - Prometheus (metrics collection)     │        │
│  │  - Grafana (visualization)              │        │
│  │  - AlertManager (alerting)              │        │
│  └─────────────────────────────────────────┘        │
└──────────────────────────────────────────────────────┘
```

### IBM Cloud Code Engine (Production)

```
┌────────────────────────────────────────────┐
│   IBM Cloud Code Engine Project            │
├────────────────────────────────────────────┤
│                                            │
│ Applications:                              │
│  - aegis9-app (Managed scaling)            │
│  - aegis9-db (Database service)            │
│                                            │
│ Functions:                                 │
│  - aegis9-webhook-handler (Serverless)     │
│                                            │
│ Jobs:                                      │
│  - aegis9-db-migration (Scheduled)         │
│  - aegis9-backup (Daily backup)            │
│                                            │
│ Configuration:                             │
│  - Environment variables                   │
│  - Secrets management                      │
│  - Auto-scaling policies                   │
└────────────────────────────────────────────┘
```

## CI/CD Pipeline

```
┌─────────────────────────────────────────────────────┐
│          GitHub Repository                          │
└────────────────────┬────────────────────────────────┘
                     │
          ┌──────────┴──────────┐
          │                     │
          ▼                     ▼
    ┌──────────────┐      ┌──────────────┐
    │ CI Pipeline  │      │  Docker Build│
    │ (Testing)    │      │   & Scan     │
    │ - Linting    │      │              │
    │ - Unit Tests │      │ - Build Image│
    │ - Coverage   │      │ - Trivy Scan │
    └──────┬───────┘      └──────┬───────┘
           │                     │
           └──────────┬──────────┘
                      │
                      ▼
              ┌──────────────────┐
              │  Push to Registry│
              │   (ICR)          │
              └──────┬───────────┘
                     │
        ┌────────────┴────────────┐
        │                         │
        ▼                         ▼
  ┌──────────────┐        ┌──────────────┐
  │   Staging    │        │  Production  │
  │ Deployment   │        │  Deployment  │
  │              │        │              │
  │ - Deploy     │        │ - Deploy     │
  │ - Smoke Test │        │ - Health Check
  │ - Validate   │        │ - Rollback (if fail)
  └──────────────┘        └──────────────┘
```

## Network Architecture

### Ingress Flow

```
┌─────────────┐
│   Browser   │
└──────┬──────┘
       │ HTTPS
       ▼
┌─────────────────────┐
│ Nginx Ingress       │
│ (TLS Termination)   │
└──────┬──────────────┘
       │ HTTP
       ├─────────────┬─────────────┐
       │             │             │
       ▼             ▼             ▼
  Frontend      Backend API    WebSocket
  (Port 3000)  (Port 5000)    (Port 5001)
```

### Database Architecture

```
┌─────────────────┐
│  Application    │
│  (Backend API)  │
└────────┬────────┘
         │
         ▼
┌────────────────────────────┐
│  SQLAlchemy ORM Layer      │
└────────┬───────────────────┘
         │
         ├─────────────────────────┐
         │                         │
    ┌────▼──────┐         ┌───────▼────┐
    │ PostgreSQL│         │  Redis     │
    │ (Primary) │         │  (Cache)   │
    │           │         │            │
    │ - Data    │         │ - Sessions │
    │ - Indexes │         │ - Queues   │
    │ - Backups │         │ - Counters │
    └───────────┘         └────────────┘
```

## Security Architecture

### Authentication & Authorization

```
┌──────────────────────┐
│   Client Request     │
└──────────┬───────────┘
           │
           ▼
┌──────────────────────┐
│ JWT Token Validation │
│ (Bearer token)       │
└──────────┬───────────┘
           │
           ▼
┌──────────────────────┐
│  Role-Based Access   │
│  Control (RBAC)      │
└──────────┬───────────┘
           │
           ▼
┌──────────────────────┐
│  Resource Access     │
│  Authorization       │
└──────────┬───────────┘
           │
           ▼
┌──────────────────────┐
│   API Endpoint       │
└──────────────────────┘
```

### Data Protection

- **In Transit**: TLS 1.3 encryption
- **At Rest**: Database encryption
- **Secrets**: Kubernetes Secrets / IBM Cloud Secrets Manager
- **Audit**: Comprehensive audit logging

## Scalability Considerations

### Horizontal Scaling

- **Frontend**: 2-10 replicas (CPU: 80%, Memory: 85%)
- **Backend**: 2-10 replicas (CPU: 80%, Memory: 85%)
- **Database**: Read replicas for scaling

### Vertical Scaling

- **CPU Limits**: 500m - 1000m per pod
- **Memory Limits**: 256Mi - 1024Mi per pod

### Performance Optimization

- **Caching**: Redis multi-tier caching
- **Database**: Connection pooling (20 connections)
- **API**: Response compression, pagination
- **Frontend**: Code splitting, lazy loading

## Disaster Recovery

### Backup Strategy

- **Daily**: Incremental database backups
- **Weekly**: Full database backups
- **Retention**: 30 days minimum
- **Location**: Separate cloud region

### Recovery Procedures

1. **RTO** (Recovery Time Objective): < 1 hour
2. **RPO** (Recovery Point Objective): < 15 minutes
3. **Failover**: Automatic to standby cluster
4. **Rollback**: Manual or automated

## Operations Dashboard

**Prometheus Metrics**:

- API response times
- Error rates
- Database query performance
- Memory/CPU usage
- Pod restart counts

**Grafana Dashboards**:

- System overview
- Performance metrics
- Resource utilization
- Error tracking
- Incident timeline
