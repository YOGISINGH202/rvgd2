# Deployment Guide

This guide covers the deployment process for the Rajasthan Voice Tour Guide application.

## Architecture Overview

The application follows a microservices architecture with the following components:

- **Backend API**: FastAPI application with PostgreSQL/PostGIS database
- **Frontend Mobile**: React Native application for iOS and Android
- **Frontend Web**: React PWA application
- **Background Tasks**: Celery workers for async processing
- **Caching**: Redis for session storage and caching
- **Monitoring**: Prometheus, Grafana, and Sentry

## Docker Deployment

### Local Development

1. Ensure Docker and Docker Compose are installed
2. Run the development environment:
   ```bash
   cd infra
   docker-compose up --build
   ```

3. Access services:
   - API: http://localhost:8000
   - Database: localhost:5432
   - Redis: localhost:6379
   - Adminer: http://localhost:8080

### Production Deployment

1. Build production images:
   ```bash
   docker build -t rajasthan-tour-guide:latest -f infra/Dockerfile .
   ```

2. Push to container registry:
   ```bash
   docker tag rajasthan-tour-guide:latest your-registry/rajasthan-tour-guide:latest
   docker push your-registry/rajasthan-tour-guide:latest
   ```

## Kubernetes Deployment

### Prerequisites

- Kubernetes cluster (AWS EKS, GKE, or local with minikube)
- kubectl configured
- helm (optional)

### Deployment Steps

1. Create secrets:
   ```bash
   kubectl apply -f infra/k8s/secrets.yaml
   ```

2. Deploy services:
   ```bash
   kubectl apply -f infra/k8s/deployment.yaml
   kubectl apply -f infra/k8s/service.yaml
   kubectl apply -f infra/k8s/ingress.yaml
   ```

3. Verify deployment:
   ```bash
   kubectl get pods
   kubectl get services
   kubectl get ingress
   ```

## Cloud Provider Deployment

### AWS Deployment

1. Create EKS cluster using eksctl:
   ```bash
   eksctl create cluster --name rajasthan-tour-cluster --version 1.21 --region us-east-1
   ```

2. Update kubeconfig:
   ```bash
   aws eks update-kubeconfig --name rajasthan-tour-cluster --region us-east-1
   ```

3. Deploy application:
   ```bash
   kubectl apply -f infra/k8s/
   ```

### Railway Deployment

1. Install Railway CLI:
   ```bash
   npm install -g @railway/cli
   ```

2. Login and initialize:
   ```bash
   railway login
   railway init
   ```

3. Deploy:
   ```bash
   railway up
   ```

## Environment Variables

Create a `.env` file with the following variables:

```env
# Database
DATABASE_URL=postgresql://user:password@host:port/database

# Redis
REDIS_URL=redis://host:port

# JWT
JWT_SECRET=your-super-secret-jwt-key
JWT_ALGORITHM=HS256
JWT_EXPIRATION_MINUTES=30

# AWS (for file storage)
AWS_ACCESS_KEY_ID=your-access-key
AWS_SECRET_ACCESS_KEY=your-secret-key
AWS_S3_BUCKET=your-bucket-name
AWS_REGION=us-east-1

# Email Service
SMTP_HOST=smtp.gmail.com
SMTP_PORT=587
SMTP_USER=your-email@gmail.com
SMTP_PASSWORD=your-app-password

# Payment Gateway
RAZORPAY_KEY_ID=your-key-id
RAZORPAY_KEY_SECRET=your-key-secret

# AI Services
HUGGINGFACE_API_KEY=your-huggingface-api-key
GOOGLE_CLOUD_API_KEY=your-google-cloud-api-key
```

## Testing Deployment

### Health Checks

1. API Health Check:
   ```bash
   curl http://your-api-url/health
   ```

2. Database Connection:
   ```bash
   # Test database connectivity
   ```

3. Redis Connection:
   ```bash
   redis-cli -h your-redis-host ping
   ```

## Monitoring and Logging

### Prometheus Metrics

The application exposes metrics at `/metrics` endpoint for Prometheus scraping.

### Log Aggregation

Use Fluentd or similar tools to collect logs from all services.

### Alerting

Set up alerts for:
- High error rates
- Slow response times
- Resource utilization
- Service downtime

## CI/CD Pipeline

The GitHub Actions pipeline handles:
- Code quality checks
- Automated testing
- Docker image building
- Deployment to staging/production

## Security Considerations

1. Use HTTPS in production
2. Regular security scanning
3. Keep dependencies updated
4. Implement proper authentication and authorization
5. Use secrets management for sensitive data

## Troubleshooting

### Common Issues

1. **Database Connection Failed**
   - Check DATABASE_URL environment variable
   - Verify database service is running
   - Check network connectivity

2. **Redis Connection Failed**
   - Verify Redis service is running
   - Check REDIS_URL configuration

3. **Authentication Issues**
   - Verify JWT_SECRET is set correctly
   - Check token expiration settings

### Debugging Commands

```bash
# Check pod status
kubectl get pods

# View pod logs
kubectl logs <pod-name>

# Describe pod for detailed info
kubectl describe pod <pod-name>

# Port forward for local testing
kubectl port-forward service/rajasthan-tour-guide-api 8000:80
```

## Performance Optimization

1. Use CDN for static assets
2. Implement caching strategies
3. Optimize database queries
4. Use connection pooling
5. Monitor resource usage and scale accordingly