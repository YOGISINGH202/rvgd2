#!/usr/bin/env python3
"""
Performance Optimization Script for Rajasthan Voice Tour Guide
Implements and monitors performance optimizations
"""

import os
import sys
import time
import logging
import asyncio
import functools
from typing import Callable, Any
import redis
import psycopg2
from sqlalchemy import create_engine, text
import json
from datetime import datetime, timedelta

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

class PerformanceOptimizer:
    def __init__(self, config_file: str = None):
        self.config = self.load_config(config_file)
        self.redis_client = self.setup_redis()
        self.db_engine = self.setup_database()
        self.metrics = {}
        
    def load_config(self, config_file: str = None) -> dict:
        """Load configuration"""
        default_config = {
            "redis": {
                "host": "localhost",
                "port": 6379,
                "db": 0
            },
            "database": {
                "url": "postgresql://user:password@localhost:5432/rajasthan_tour"
            },
            "caching": {
                "default_ttl": 300,  # 5 minutes
                "long_ttl": 3600,    # 1 hour
                "short_ttl": 60      # 1 minute
            },
            "performance": {
                "target_response_time": 0.2,  # 200ms
                "max_concurrent_requests": 100
            }
        }
        
        if config_file and os.path.exists(config_file):
            with open(config_file, 'r') as f:
                user_config = json.load(f)
                default_config.update(user_config)
        
        return default_config
    
    def setup_redis(self):
        """Setup Redis connection"""
        try:
            redis_config = self.config["redis"]
            client = redis.Redis(
                host=redis_config["host"],
                port=redis_config["port"],
                db=redis_config["db"],
                decode_responses=True
            )
            # Test connection
            client.ping()
            logger.info("Redis connection established")
            return client
        except Exception as e:
            logger.error(f"Failed to connect to Redis: {e}")
            return None
    
    def setup_database(self):
        """Setup database connection"""
        try:
            db_url = self.config["database"]["url"]
            engine = create_engine(db_url, pool_pre_ping=True)
            # Test connection
            with engine.connect() as conn:
                conn.execute(text("SELECT 1"))
            logger.info("Database connection established")
            return engine
        except Exception as e:
            logger.error(f"Failed to connect to database: {e}")
            return None
    
    def cache_result(self, ttl: int = None):
        """Cache decorator for function results"""
        def decorator(func: Callable) -> Callable:
            @functools.wraps(func)
            async def async_wrapper(*args, **kwargs):
                if not self.redis_client:
                    return await func(*args, **kwargs)
                
                # Create cache key
                cache_key = f"{func.__name__}:{hash(str(args) + str(kwargs))}"
                
                # Try to get from cache
                try:
                    cached_result = self.redis_client.get(cache_key)
                    if cached_result:
                        logger.debug(f"Cache hit for {func.__name__}")
                        return json.loads(cached_result)
                except Exception as e:
                    logger.warning(f"Cache read failed: {e}")
                
                # Execute function
                try:
                    start_time = time.time()
                    result = await func(*args, **kwargs)
                    execution_time = time.time() - start_time
                    
                    # Cache result
                    try:
                        cache_ttl = ttl or self.config["caching"]["default_ttl"]
                        self.redis_client.setex(
                            cache_key, 
                            cache_ttl, 
                            json.dumps(result, default=str)
                        )
                        logger.debug(f"Cached result for {func.__name__} (took {execution_time:.3f}s)")
                    except Exception as e:
                        logger.warning(f"Cache write failed: {e}")
                    
                    # Track performance
                    self.track_performance(func.__name__, execution_time)
                    
                    return result
                except Exception as e:
                    logger.error(f"Function execution failed: {e}")
                    raise
            
            @functools.wraps(func)
            def sync_wrapper(*args, **kwargs):
                if not self.redis_client:
                    return func(*args, **kwargs)
                
                # Create cache key
                cache_key = f"{func.__name__}:{hash(str(args) + str(kwargs))}"
                
                # Try to get from cache
                try:
                    cached_result = self.redis_client.get(cache_key)
                    if cached_result:
                        logger.debug(f"Cache hit for {func.__name__}")
                        return json.loads(cached_result)
                except Exception as e:
                    logger.warning(f"Cache read failed: {e}")
                
                # Execute function
                try:
                    start_time = time.time()
                    result = func(*args, **kwargs)
                    execution_time = time.time() - start_time
                    
                    # Cache result
                    try:
                        cache_ttl = ttl or self.config["caching"]["default_ttl"]
                        self.redis_client.setex(
                            cache_key, 
                            cache_ttl, 
                            json.dumps(result, default=str)
                        )
                        logger.debug(f"Cached result for {func.__name__} (took {execution_time:.3f}s)")
                    except Exception as e:
                        logger.warning(f"Cache write failed: {e}")
                    
                    # Track performance
                    self.track_performance(func.__name__, execution_time)
                    
                    return result
                except Exception as e:
                    logger.error(f"Function execution failed: {e}")
                    raise
            
            # Return appropriate wrapper based on function type
            return async_wrapper if asyncio.iscoroutinefunction(func) else sync_wrapper
        return decorator
    
    def track_performance(self, function_name: str, execution_time: float):
        """Track function performance metrics"""
        if function_name not in self.metrics:
            self.metrics[function_name] = {
                "calls": 0,
                "total_time": 0.0,
                "max_time": 0.0,
                "min_time": float('inf')
            }
        
        metrics = self.metrics[function_name]
        metrics["calls"] += 1
        metrics["total_time"] += execution_time
        metrics["max_time"] = max(metrics["max_time"], execution_time)
        metrics["min_time"] = min(metrics["min_time"], execution_time)
        
        # Log performance warnings
        target_time = self.config["performance"]["target_response_time"]
        if execution_time > target_time:
            logger.warning(f"Slow performance in {function_name}: {execution_time:.3f}s > {target_time:.3f}s")
    
    def optimize_database_queries(self):
        """Optimize database queries with indexing"""
        if not self.db_engine:
            logger.error("Database connection not available")
            return
        
        optimization_queries = [
            # Spatial index for POIs
            """
            CREATE INDEX IF NOT EXISTS idx_pois_geog 
            ON pois 
            USING GIST (geog);
            """,
            
            # Index for POI categories
            """
            CREATE INDEX IF NOT EXISTS idx_pois_category 
            ON pois (category);
            """,
            
            # Composite index for user reviews
            """
            CREATE INDEX IF NOT EXISTS idx_reviews_user_poi 
            ON reviews (user_id, poi_id);
            """,
            
            # Index for user sessions
            """
            CREATE INDEX IF NOT EXISTS idx_user_sessions_user 
            ON user_sessions (user_id);
            """,
            
            # Index for feature usage logs
            """
            CREATE INDEX IF NOT EXISTS idx_feature_usage_date 
            ON feature_usage_logs (DATE(created_at));
            """
        ]
        
        try:
            with self.db_engine.connect() as conn:
                for query in optimization_queries:
                    conn.execute(text(query))
                conn.commit()
            logger.info("Database query optimization completed")
        except Exception as e:
            logger.error(f"Database optimization failed: {e}")
    
    def implement_connection_pooling(self):
        """Configure connection pooling"""
        # This is typically done in the database configuration
        # But we can log the recommended settings
        pooling_config = {
            "pool_size": 20,
            "max_overflow": 30,
            "pool_pre_ping": True,
            "pool_recycle": 3600,
            "pool_timeout": 30
        }
        
        logger.info(f"Connection pooling configuration: {pooling_config}")
        return pooling_config
    
    def optimize_api_endpoints(self):
        """Optimize API endpoints with pagination and caching"""
        # This would be implemented in the FastAPI routes
        optimization_tips = {
            "pagination": "Use limit/offset for large result sets",
            "caching": "Cache expensive queries with appropriate TTL",
            "compression": "Enable gzip compression for responses",
            "batching": "Allow batch operations to reduce requests"
        }
        
        logger.info("API endpoint optimization recommendations:")
        for tip, description in optimization_tips.items():
            logger.info(f"  {tip}: {description}")
    
    def generate_performance_report(self) -> dict:
        """Generate performance optimization report"""
        report = {
            "generated_at": datetime.now().isoformat(),
            "metrics": self.metrics,
            "recommendations": [],
            "summary": {}
        }
        
        # Generate summary statistics
        total_calls = sum(m["calls"] for m in self.metrics.values())
        avg_response_time = (
            sum(m["total_time"] for m in self.metrics.values()) / total_calls 
            if total_calls > 0 else 0
        )
        
        report["summary"] = {
            "total_function_calls": total_calls,
            "average_response_time": round(avg_response_time, 3),
            "functions_monitored": len(self.metrics)
        }
        
        # Generate recommendations
        target_time = self.config["performance"]["target_response_time"]
        for func_name, metrics in self.metrics.items():
            avg_time = metrics["total_time"] / metrics["calls"]
            if avg_time > target_time:
                report["recommendations"].append({
                    "function": func_name,
                    "current_avg_time": round(avg_time, 3),
                    "target_time": target_time,
                    "improvement_needed": round(avg_time - target_time, 3)
                })
        
        # Save report
        with open('performance_optimization_report.json', 'w') as f:
            json.dump(report, f, indent=2)
        
        logger.info("Performance optimization report generated")
        return report
    
    def run_optimization_suite(self):
        """Run complete performance optimization suite"""
        logger.info("Starting performance optimization suite...")
        
        # 1. Optimize database queries
        self.optimize_database_queries()
        
        # 2. Configure connection pooling
        self.implement_connection_pooling()
        
        # 3. Optimize API endpoints
        self.optimize_api_endpoints()
        
        # 4. Generate report
        report = self.generate_performance_report()
        
        logger.info("Performance optimization suite completed")
        return report

# Example usage with optimized functions
optimizer = PerformanceOptimizer()

@optimizer.cache_result(ttl=300)
async def get_popular_pois_async(limit: int = 10):
    """Optimized async function to get popular POIs"""
    # Simulate database query
    await asyncio.sleep(0.1)  # Simulate I/O operation
    return [{"id": i, "name": f"POI {i}", "rating": 4.5} for i in range(limit)]

@optimizer.cache_result(ttl=60)
def get_user_profile_sync(user_id: int):
    """Optimized sync function to get user profile"""
    # Simulate database query
    time.sleep(0.05)  # Simulate I/O operation
    return {"id": user_id, "name": f"User {user_id}", "preferences": {"language": "en"}}

def main():
    """Main function to run performance optimization"""
    optimizer.run_optimization_suite()

if __name__ == '__main__':
    main()