#!/bin/bash
set -e

# Aegis-9 Deployment Automation Script
# This script handles the complete deployment of Aegis-9 to Kubernetes/Code Engine

echo "🚀 Aegis-9 Deployment Script"
echo "=================================="

# Configuration
NAMESPACE=${NAMESPACE:-aegis9}
ENVIRONMENT=${ENVIRONMENT:-production}
REGISTRY=${REGISTRY:-icr.io/aegis9}
KUBECONFIG=${KUBECONFIG:-~/.kube/config}

# Color codes
GREEN='\033[0;32m'
BLUE='\033[0;34m'
RED='\033[0;31m'
NC='\033[0m'

log_info() {
    echo -e "${BLUE}ℹ${NC} $1"
}

log_success() {
    echo -e "${GREEN}✓${NC} $1"
}

log_error() {
    echo -e "${RED}✗${NC} $1"
    exit 1
}

# Check prerequisites
check_prerequisites() {
    log_info "Checking prerequisites..."
    
    command -v kubectl &> /dev/null || log_error "kubectl not found"
    command -v docker &> /dev/null || log_error "docker not found"
    
    log_success "All prerequisites met"
}

# Create namespace
create_namespace() {
    log_info "Creating namespace: $NAMESPACE"
    kubectl create namespace $NAMESPACE --dry-run=client -o yaml | kubectl apply -f -
    log_success "Namespace ready"
}

# Create secrets
create_secrets() {
    log_info "Creating secrets..."
    
    # Database credentials
    kubectl create secret generic database-config \
        --from-literal=url="postgresql://user:pass@db:5432/aegis9" \
        --namespace=$NAMESPACE \
        --dry-run=client -o yaml | kubectl apply -f -
    
    # WatsonX credentials
    kubectl create secret generic watsonx-credentials \
        --from-literal=api-key="${WATSONX_API_KEY}" \
        --namespace=$NAMESPACE \
        --dry-run=client -o yaml | kubectl apply -f -
    
    log_success "Secrets created"
}

# Build Docker images
build_images() {
    log_info "Building Docker images..."
    
    docker build -f Dockerfile --target backend-builder -t $REGISTRY/backend:latest .
    docker build -f Dockerfile --target frontend-builder -t $REGISTRY/frontend:latest .
    
    log_success "Images built"
}

# Push Docker images
push_images() {
    log_info "Pushing Docker images to registry..."
    
    docker push $REGISTRY/backend:latest
    docker push $REGISTRY/frontend:latest
    
    log_success "Images pushed"
}

# Deploy Kubernetes resources
deploy_kubernetes() {
    log_info "Deploying Kubernetes resources..."
    
    kubectl apply -f deployment.yaml -n $NAMESPACE
    kubectl apply -f service.yaml -n $NAMESPACE
    kubectl apply -f ingress.yaml -n $NAMESPACE
    kubectl apply -f configmap.yaml -n $NAMESPACE
    
    log_success "Kubernetes resources deployed"
}

# Wait for rollout
wait_for_rollout() {
    log_info "Waiting for rollout to complete..."
    
    kubectl rollout status deployment/aegis9-backend -n $NAMESPACE --timeout=5m
    kubectl rollout status deployment/aegis9-frontend -n $NAMESPACE --timeout=5m
    
    log_success "Rollout complete"
}

# Run database migrations
run_migrations() {
    log_info "Running database migrations..."
    
    kubectl run aegis9-migrate \
        --image=$REGISTRY/backend:latest \
        --restart=Never \
        --namespace=$NAMESPACE \
        -- python -m alembic upgrade head
    
    log_success "Migrations completed"
}

# Verify deployment
verify_deployment() {
    log_info "Verifying deployment..."
    
    echo ""
    echo "Deployments:"
    kubectl get deployments -n $NAMESPACE
    
    echo ""
    echo "Pods:"
    kubectl get pods -n $NAMESPACE
    
    echo ""
    echo "Services:"
    kubectl get services -n $NAMESPACE
    
    log_success "Deployment verification complete"
}

# Generate deployment report
generate_report() {
    log_info "Generating deployment report..."
    
    REPORT="DEPLOYMENT_REPORT_$(date +%Y%m%d_%H%M%S).txt"
    
    {
        echo "Aegis-9 Deployment Report"
        echo "Generated: $(date)"
        echo "Environment: $ENVIRONMENT"
        echo "Namespace: $NAMESPACE"
        echo ""
        echo "=== Deployments ==="
        kubectl get deployments -n $NAMESPACE -o wide
        echo ""
        echo "=== Pods ==="
        kubectl get pods -n $NAMESPACE -o wide
        echo ""
        echo "=== Services ==="
        kubectl get services -n $NAMESPACE -o wide
        echo ""
        echo "=== Ingress ==="
        kubectl get ingress -n $NAMESPACE -o wide
    } > $REPORT
    
    log_success "Report saved to: $REPORT"
}

# Main deployment flow
main() {
    log_info "Starting Aegis-9 deployment..."
    
    check_prerequisites
    create_namespace
    create_secrets
    build_images
    push_images
    deploy_kubernetes
    wait_for_rollout
    run_migrations
    verify_deployment
    generate_report
    
    echo ""
    log_success "🎉 Aegis-9 deployed successfully!"
    echo ""
    log_info "Next steps:"
    echo "  1. Access the UI at: https://aegis9.example.com"
    echo "  2. Access the API at: https://api.aegis9.example.com"
    echo "  3. Monitor with: kubectl logs -f deployment/aegis9-backend -n $NAMESPACE"
}

# Run main if script is executed directly
if [[ "${BASH_SOURCE[0]}" == "${0}" ]]; then
    main "$@"
fi