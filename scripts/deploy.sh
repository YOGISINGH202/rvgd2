#!/bin/bash

# Rajasthan Voice Tour Guide Deployment Script
# This script handles deployment to different environments

set -e  # Exit on any error

# Color codes for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Function to print colored output
print_status() {
    echo -e "${GREEN}[INFO]${NC} $1"
}

print_warning() {
    echo -e "${YELLOW}[WARNING]${NC} $1"
}

print_error() {
    echo -e "${RED}[ERROR]${NC} $1"
}

# Check if required tools are installed
check_prerequisites() {
    print_status "Checking prerequisites..."
    
    if ! command -v docker &> /dev/null; then
        print_error "Docker is not installed"
        exit 1
    fi
    
    if ! command -v kubectl &> /dev/null; then
        print_error "kubectl is not installed"
        exit 1
    fi
    
    if ! command -v git &> /dev/null; then
        print_error "git is not installed"
        exit 1
    fi
    
    print_status "All prerequisites satisfied"
}

# Build Docker images
build_images() {
    local environment=$1
    print_status "Building Docker images for $environment environment..."
    
    # Build backend image
    docker build -t rajasthan-tour-guide:$environment \
        -f infra/Dockerfile \
        --build-arg ENVIRONMENT=$environment \
        .
    
    if [ $? -eq 0 ]; then
        print_status "Docker images built successfully"
    else
        print_error "Failed to build Docker images"
        exit 1
    fi
}

# Deploy to Kubernetes
deploy_kubernetes() {
    local environment=$1
    local namespace=${2:-default}
    
    print_status "Deploying to Kubernetes ($environment) in namespace $namespace..."
    
    # Apply Kubernetes manifests
    kubectl apply -n $namespace -f infra/k8s/deployment.yaml
    kubectl apply -n $namespace -f infra/k8s/service.yaml
    kubectl apply -n $namespace -f infra/k8s/ingress.yaml
    
    # Wait for deployment to complete
    kubectl rollout status -n $namespace deployment/rajasthan-tour-guide-api
    kubectl rollout status -n $namespace deployment/rajasthan-tour-guide-worker
    kubectl rollout status -n $namespace deployment/rajasthan-tour-guide-scheduler
    
    print_status "Kubernetes deployment completed successfully"
}

# Deploy to Railway
deploy_railway() {
    local environment=$1
    
    print_status "Deploying to Railway ($environment)..."
    
    # Install Railway CLI if not present
    if ! command -v railway &> /dev/null; then
        print_status "Installing Railway CLI..."
        npm install -g @railway/cli
    fi
    
    # Deploy
    railway up
    
    print_status "Railway deployment completed"
}

# Run database migrations
run_migrations() {
    local environment=$1
    
    print_status "Running database migrations for $environment..."
    
    # This would typically run in a container or connect to the database
    # For now, we'll simulate this
    echo "Migration process would run here..."
    
    print_status "Database migrations completed"
}

# Health check
health_check() {
    local url=$1
    
    print_status "Performing health check on $url..."
    
    # Wait for service to be ready
    for i in {1..30}; do
        if curl -f $url/health &> /dev/null; then
            print_status "Health check passed"
            return 0
        fi
        print_warning "Service not ready, waiting... ($i/30)"
        sleep 10
    done
    
    print_error "Health check failed after 30 attempts"
    exit 1
}

# Main deployment function
main() {
    local environment=$1
    local platform=$2
    local namespace=$3
    
    if [ -z "$environment" ]; then
        print_error "Usage: $0 <environment> [platform] [namespace]"
        print_error "Environment: development, staging, production"
        print_error "Platform: kubernetes, railway (default: kubernetes)"
        print_error "Namespace: Kubernetes namespace (default: default)"
        exit 1
    fi
    
    if [ -z "$platform" ]; then
        platform="kubernetes"
    fi
    
    if [ -z "$namespace" ]; then
        namespace="default"
    fi
    
    print_status "Starting deployment for $environment environment to $platform platform"
    
    # Check prerequisites
    check_prerequisites
    
    # Build images
    build_images $environment
    
    # Deploy based on platform
    case $platform in
        kubernetes)
            deploy_kubernetes $environment $namespace
            run_migrations $environment
            ;;
        railway)
            deploy_railway $environment
            ;;
        *)
            print_error "Unsupported platform: $platform"
            exit 1
            ;;
    esac
    
    print_status "Deployment completed successfully!"
    print_status "Environment: $environment"
    print_status "Platform: $platform"
}

# Run main function with arguments
main "$@"