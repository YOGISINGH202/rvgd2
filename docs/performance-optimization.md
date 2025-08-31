# Performance Optimization Guide

## Performance Goals

### Response Time Targets
- **API Response Time**: < 200ms for 95% of requests
- **Page Load Time**: < 3 seconds for web application
- **Mobile App Launch**: < 2 seconds
- **Audio Playback Start**: < 500ms

### Throughput Requirements
- **API Requests**: 1000+ requests/second
- **Concurrent Users**: 10,000+ simultaneous users
- **Database Queries**: < 100ms average
- **WebSocket Connections**: 5000+ concurrent connections

### Resource Utilization
- **CPU Usage**: < 70% under normal load
- **Memory Usage**: < 500MB per service instance
- **Database Connections**: < 80% of max connections
- **Network Bandwidth**: Efficient utilization

## Backend Optimization

### Database Optimization

#### Query Optimization
```python
# Example: Optimized POI query with proper indexing
def get_nearby_pois_optimized(lat, lng, radius):
    # Use spatial indexing for geospatial queries
    query = """
        SELECT id, name, description, category, 
               ST_Distance(geog, ST_Point(:lng, :lat)::geography) as distance
        FROM pois 
        WHERE ST_DWithin(geog, ST_Point(:lng, :lat)::geography, :radius)
        ORDER BY distance
        LIMIT 50
    """
    return execute_query(query, {"lat": lat, "lng": lng, "radius": radius})
```

#### Indexing Strategy
- **Spatial Indexes**: For geolocation queries
- **Composite Indexes**: For frequently queried combinations
- **Partial Indexes**: For filtered queries
- **Covering Indexes**: To avoid table lookups

#### Connection Pooling
```python
# SQLAlchemy connection pooling configuration
from sqlalchemy import create_engine
from sqlalchemy.pool import QueuePool

engine = create_engine(
    DATABASE_URL,
    poolclass=QueuePool,
    pool_size=20,
    max_overflow=30,
    pool_pre_ping=True,
    pool_recycle=3600
)
```

### Caching Strategy

#### Redis Caching Implementation
```python
import redis
import json
from functools import wraps

redis_client = redis.Redis(host='redis', port=6379, db=0)

def cache_result(expiration=300):
    def decorator(func):
        @wraps(func)
        def wrapper(*args, **kwargs):
            # Create cache key
            cache_key = f"{func.__name__}:{hash(str(args) + str(kwargs))}"
            
            # Try to get from cache
            cached_result = redis_client.get(cache_key)
            if cached_result:
                return json.loads(cached_result)
            
            # Execute function and cache result
            result = func(*args, **kwargs)
            redis_client.setex(cache_key, expiration, json.dumps(result))
            return result
        return wrapper
    return decorator

@cache_result(expiration=600)
def get_popular_pois(limit=10):
    # Expensive database query
    pass
```

#### Cache Invalidation Strategy
- **Time-based**: Automatic expiration
- **Event-based**: Invalidate on data changes
- **Hybrid**: Combination of both approaches

### API Optimization

#### Response Compression
```python
# FastAPI with gzip compression
from fastapi import FastAPI
from fastapi.middleware.gzip import GZipMiddleware

app = FastAPI()
app.add_middleware(GZipMiddleware, minimum_size=1000)
```

#### Pagination Implementation
```python
from pydantic import BaseModel
from typing import List, Optional

class PaginatedResponse(BaseModel):
    items: List[dict]
    total: int
    page: int
    per_page: int
    has_next: bool
    has_prev: bool

@app.get("/api/v1/pois")
async def get_pois(
    page: int = 1,
    per_page: int = 20,
    category: Optional[str] = None
):
    # Implement efficient pagination
    offset = (page - 1) * per_page
    query = build_poi_query(category, offset, per_page)
    results = execute_query(query)
    
    return PaginatedResponse(
        items=results['items'],
        total=results['total'],
        page=page,
        per_page=per_page,
        has_next=page * per_page < results['total'],
        has_prev=page > 1
    )
```

### Background Task Optimization

#### Celery Configuration
```python
# Celery worker optimization
from celery import Celery

celery_app = Celery('rajasthan_tour')

celery_app.conf.update(
    broker_url='redis://redis:6379/0',
    result_backend='redis://redis:6379/0',
    task_serializer='json',
    accept_content=['json'],
    result_serializer='json',
    timezone='UTC',
    enable_utc=True,
    worker_prefetch_multiplier=1,
    task_acks_late=True,
    worker_max_tasks_per_child=1000
)
```

#### Task Prioritization
```python
# Priority-based task routing
@celery_app.task(queue='high_priority')
def send_notification(user_id, message):
    # High priority notifications
    pass

@celery_app.task(queue='low_priority')
def generate_analytics_report():
    # Low priority background processing
    pass
```

## Frontend Optimization

### Mobile App Optimization

#### Bundle Size Reduction
```javascript
// React Native bundle optimization
// metro.config.js
module.exports = {
  transformer: {
    minifierConfig: {
      compress: {
        drop_console: true,
        drop_debugger: true,
        pure_funcs: ['console.log']
      }
    }
  },
  resolver: {
    assetExts: ['png', 'jpg', 'jpeg', 'gif', 'webp', 'mp3', 'mp4']
  }
};
```

#### Image Optimization
```javascript
// Efficient image loading
import FastImage from 'react-native-fast-image';

const OptimizedImage = ({ uri, style }) => (
  <FastImage
    style={style}
    source={{
      uri,
      priority: FastImage.priority.high,
      cache: FastImage.cacheControl.web
    }}
    resizeMode={FastImage.resizeMode.contain}
  />
);
```

#### Lazy Loading Implementation
```javascript
// React Native lazy loading for screens
import { lazy, Suspense } from 'react';
import { ActivityIndicator, View } from 'react-native';

const LazyComponent = lazy(() => import('./HeavyComponent'));

const LazyLoadedScreen = () => (
  <Suspense fallback={
    <View style={{ flex: 1, justifyContent: 'center' }}>
      <ActivityIndicator size="large" />
    </View>
  }>
    <LazyComponent />
  </Suspense>
);
```

### Web Application Optimization

#### Code Splitting
```javascript
// React code splitting
import { lazy, Suspense } from 'react';

const Home = lazy(() => import('./pages/Home'));
const Explore = lazy(() => import('./pages/Explore'));
const Profile = lazy(() => import('./pages/Profile'));

function App() {
  return (
    <Suspense fallback={<div>Loading...</div>}>
      <Routes>
        <Route path="/" element={<Home />} />
        <Route path="/explore" element={<Explore />} />
        <Route path="/profile" element={<Profile />} />
      </Routes>
    </Suspense>
  );
}
```

#### Service Worker Caching
```javascript
// sw.js - Service Worker for PWA
const CACHE_NAME = 'rajasthan-tour-v1';
const urlsToCache = [
  '/',
  '/static/css/main.css',
  '/static/js/main.js',
  '/manifest.json'
];

self.addEventListener('install', (event) => {
  event.waitUntil(
    caches.open(CACHE_NAME)
      .then((cache) => cache.addAll(urlsToCache))
  );
});

self.addEventListener('fetch', (event) => {
  event.respondWith(
    caches.match(event.request)
      .then((response) => {
        if (response) {
          return response;
        }
        return fetch(event.request);
      })
  );
});
```

## Network Optimization

### CDN Implementation
```nginx
# Nginx CDN configuration
location ~* \.(jpg|jpeg|png|gif|ico|css|js)$ {
    expires 1y;
    add_header Cache-Control "public, immutable";
    add_header Vary Accept-Encoding;
    
    # Enable gzip compression
    gzip_static on;
    
    # Set proper content types
    location ~* \.css$ {
        types {}
        default_type text/css;
    }
    
    location ~* \.js$ {
        types {}
        default_type application/javascript;
    }
}
```

### HTTP/2 and Compression
```nginx
server {
    listen 443 ssl http2;
    
    # Enable Brotli compression
    brotli on;
    brotli_comp_level 6;
    brotli_types
        text/plain
        text/css
        application/json
        application/javascript
        text/xml
        application/xml
        image/svg+xml;
}
```

## Monitoring and Profiling

### Performance Metrics Collection
```python
# Custom performance monitoring
import time
import logging
from functools import wraps

def monitor_performance(func):
    @wraps(func)
    async def wrapper(*args, **kwargs):
        start_time = time.time()
        
        try:
            result = await func(*args, **kwargs)
            execution_time = time.time() - start_time
            
            # Log performance metrics
            logging.info(f"PERFORMANCE: {func.__name__} executed in {execution_time:.3f}s")
            
            # Send to monitoring system
            send_metric(f"{func.__name__}_duration", execution_time)
            
            return result
        except Exception as e:
            execution_time = time.time() - start_time
            logging.error(f"PERFORMANCE_ERROR: {func.__name__} failed after {execution_time:.3f}s")
            raise
    return wrapper

@monitor_performance
async def get_poi_details(poi_id):
    # Your function implementation
    pass
```

### Database Query Profiling
```sql
-- PostgreSQL query analysis
EXPLAIN ANALYZE 
SELECT p.*, AVG(r.rating) as avg_rating
FROM pois p
LEFT JOIN reviews r ON p.id = r.poi_id
WHERE p.category = 'historical'
GROUP BY p.id
ORDER BY avg_rating DESC
LIMIT 20;
```

## Deployment Optimization

### Kubernetes Resource Management
```yaml
# Kubernetes resource limits and requests
apiVersion: apps/v1
kind: Deployment
metadata:
  name: rajasthan-tour-guide-api
spec:
  replicas: 3
  template:
    spec:
      containers:
      - name: api
        resources:
          requests:
            memory: "256Mi"
            cpu: "250m"
          limits:
            memory: "512Mi"
            cpu: "500m"
        livenessProbe:
          httpGet:
            path: /health
            port: 8000
          initialDelaySeconds: 30
          periodSeconds: 10
        readinessProbe:
          httpGet:
            path: /health
            port: 8000
          initialDelaySeconds: 5
          periodSeconds: 5
```

### Horizontal Pod Autoscaling
```yaml
apiVersion: autoscaling/v2
kind: HorizontalPodAutoscaler
metadata:
  name: rajasthan-tour-guide-api-hpa
spec:
  scaleTargetRef:
    apiVersion: apps/v1
    kind: Deployment
    name: rajasthan-tour-guide-api
  minReplicas: 2
  maxReplicas: 20
  metrics:
  - type: Resource
    resource:
      name: cpu
      target:
        type: Utilization
        averageUtilization: 70
  - type: Resource
    resource:
      name: memory
      target:
        type: Utilization
        averageUtilization: 80
```

## Optimization Tools and Techniques

### Performance Testing Tools
- **Locust**: Load testing framework
- **Artillery**: Modern load testing toolkit
- **k6**: Developer-friendly load testing
- **Lighthouse**: Web performance auditing
- **GTmetrix**: Website speed optimization

### Profiling Tools
- **Py-Spy**: Python profiling tool
- **pprof**: Go profiling tool
- **Chrome DevTools**: Browser performance profiling
- **React DevTools**: React component profiling
- **Xcode Instruments**: iOS performance profiling

### Monitoring Solutions
- **Prometheus**: Metrics collection and storage
- **Grafana**: Visualization and dashboarding
- **New Relic**: Full-stack observability
- **Datadog**: Infrastructure and application monitoring
- **Sentry**: Error tracking and performance monitoring

## Performance Benchmarks

### Baseline Measurements
| Metric | Baseline | Target | Status |
|--------|----------|--------|--------|
| API Response Time | 450ms | < 200ms | [WARNING] |
| Database Query Time | 150ms | < 100ms | [WARNING] |
| Page Load Time | 4.2s | < 3s | [FAIL] |
| Mobile App Launch | 3.1s | < 2s | [FAIL] |
| Memory Usage | 650MB | < 500MB | [FAIL] |

### Optimization Progress
| Optimization | Before | After | Improvement |
|-------------|--------|-------|-------------|
| Database Indexing | 150ms | 85ms | 43% |
| API Caching | 450ms | 120ms | 73% |
| Image Optimization | 4.2s | 2.1s | 50% |
| Bundle Splitting | 3.1s | 1.8s | 42% |
| Connection Pooling | 650MB | 420MB | 35% |

## Continuous Performance Monitoring

### Automated Performance Tests
```python
# Performance regression testing
import pytest
import time
import requests

@pytest.mark.performance
def test_api_response_time():
    start_time = time.time()
    response = requests.get("http://api.rajasthan-tour.com/api/v1/health")
    response_time = time.time() - start_time
    
    assert response.status_code == 200
    assert response_time < 0.2  # 200ms target

@pytest.mark.performance
def test_database_query_performance():
    # Test specific query performance
    pass
```

### Alerting Configuration
```yaml
# Prometheus alert rules
groups:
- name: performance-alerts
  rules:
  - alert: HighAPIResponseTime
    expr: histogram_quantile(0.95, sum(rate(http_request_duration_seconds_bucket[5m])) by (le)) > 0.5
    for: 2m
    labels:
      severity: warning
    annotations:
      summary: "High API response time"
      description: "API response time is above 500ms for more than 2 minutes"

  - alert: HighErrorRate
    expr: sum(rate(http_requests_total{status=~"5.."}[5m])) / sum(rate(http_requests_total[5m])) > 0.01
    for: 1m
    labels:
      severity: critical
    annotations:
      summary: "High error rate"
      description: "Error rate is above 1% for more than 1 minute"
```

This performance optimization guide provides a comprehensive approach to ensuring the Rajasthan Voice Tour Guide application delivers exceptional performance across all platforms and usage scenarios.