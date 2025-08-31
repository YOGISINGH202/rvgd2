#!/usr/bin/env python3
"""
Launch Monitoring Setup Script for Rajasthan Voice Tour Guide
Sets up comprehensive monitoring for production deployment
"""

import os
import sys
import json
import logging
from datetime import datetime
from typing import Dict, List, Any

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

class LaunchMonitoringSetup:
    def __init__(self):
        self.monitoring_config = {
            "prometheus": {},
            "grafana": {},
            "alerting": {},
            "logging": {},
            "apm": {}
        }
    
    def setup_prometheus_config(self):
        """Setup Prometheus monitoring configuration"""
        logger.info("Setting up Prometheus configuration...")
        
        prometheus_config = {
            "global": {
                "scrape_interval": "15s",
                "evaluation_interval": "15s"
            },
            "scrape_configs": [
                {
                    "job_name": "rajasthan-tour-guide",
                    "static_configs": [
                        {
                            "targets": ["localhost:8000"]
                        }
                    ],
                    "metrics_path": "/metrics"
                },
                {
                    "job_name": "redis",
                    "static_configs": [
                        {
                            "targets": ["localhost:9121"]
                        }
                    ]
                },
                {
                    "job_name": "postgresql",
                    "static_configs": [
                        {
                            "targets": ["localhost:9187"]
                        }
                    ]
                }
            ]
        }
        
        # Save Prometheus config
        os.makedirs("monitoring/prometheus", exist_ok=True)
        with open("monitoring/prometheus/prometheus.yml", 'w') as f:
            json.dump(prometheus_config, f, indent=2)
        
        self.monitoring_config["prometheus"] = {
            "config_file": "monitoring/prometheus/prometheus.yml",
            "status": "configured"
        }
        
        logger.info("✓ Prometheus configuration setup complete")
    
    def setup_grafana_dashboards(self):
        """Setup Grafana dashboards"""
        logger.info("Setting up Grafana dashboards...")
        
        # Create dashboards directory
        os.makedirs("monitoring/grafana/dashboards", exist_ok=True)
        
        # Main application dashboard
        app_dashboard = {
            "dashboard": {
                "title": "Rajasthan Tour Guide - Application Metrics",
                "panels": [
                    {
                        "title": "API Response Time",
                        "type": "graph",
                        "targets": [
                            {
                                "expr": "histogram_quantile(0.95, sum(rate(http_request_duration_seconds_bucket[5m])) by (le))",
                                "legendFormat": "95th percentile"
                            }
                        ]
                    },
                    {
                        "title": "Active Users",
                        "type": "singlestat",
                        "targets": [
                            {
                                "expr": "active_users_count"
                            }
                        ]
                    },
                    {
                        "title": "Database Connections",
                        "type": "graph",
                        "targets": [
                            {
                                "expr": "pg_stat_database_numbackends"
                            }
                        ]
                    }
                ]
            }
        }
        
        # Save dashboard
        with open("monitoring/grafana/dashboards/app_metrics.json", 'w') as f:
            json.dump(app_dashboard, f, indent=2)
        
        self.monitoring_config["grafana"] = {
            "dashboards_dir": "monitoring/grafana/dashboards",
            "main_dashboard": "app_metrics.json",
            "status": "configured"
        }
        
        logger.info("✓ Grafana dashboards setup complete")
    
    def setup_alerting_rules(self):
        """Setup alerting rules"""
        logger.info("Setting up alerting rules...")
        
        # Create alerts directory
        os.makedirs("monitoring/alerts", exist_ok=True)
        
        # Critical alerts
        critical_alerts = {
            "groups": [
                {
                    "name": "critical-alerts",
                    "rules": [
                        {
                            "alert": "HighAPIErrorRate",
                            "expr": "sum(rate(http_requests_total{status=~\"5..\"}[5m])) / sum(rate(http_requests_total[5m])) > 0.01",
                            "for": "1m",
                            "labels": {
                                "severity": "critical"
                            },
                            "annotations": {
                                "summary": "High API error rate detected",
                                "description": "API error rate is above 1% for more than 1 minute"
                            }
                        },
                        {
                            "alert": "HighResponseTime",
                            "expr": "histogram_quantile(0.95, sum(rate(http_request_duration_seconds_bucket[5m])) by (le)) > 0.5",
                            "for": "2m",
                            "labels": {
                                "severity": "warning"
                            },
                            "annotations": {
                                "summary": "High API response time",
                                "description": "API response time is above 500ms for more than 2 minutes"
                            }
                        }
                    ]
                }
            ]
        }
        
        # Save alerting rules
        with open("monitoring/alerts/critical_alerts.yml", 'w') as f:
            # Convert to YAML format
            yaml_content = """groups:
- name: critical-alerts
  rules:
  - alert: HighAPIErrorRate
    expr: sum(rate(http_requests_total{status=~"5.."}[5m])) / sum(rate(http_requests_total[5m])) > 0.01
    for: 1m
    labels:
      severity: critical
    annotations:
      summary: High API error rate detected
      description: API error rate is above 1% for more than 1 minute

  - alert: HighResponseTime
    expr: histogram_quantile(0.95, sum(rate(http_request_duration_seconds_bucket[5m])) by (le)) > 0.5
    for: 2m
    labels:
      severity: warning
    annotations:
      summary: High API response time
      description: API response time is above 500ms for more than 2 minutes
"""
            f.write(yaml_content)
        
        self.monitoring_config["alerting"] = {
            "rules_file": "monitoring/alerts/critical_alerts.yml",
            "status": "configured"
        }
        
        logger.info("✓ Alerting rules setup complete")
    
    def setup_logging_configuration(self):
        """Setup centralized logging configuration"""
        logger.info("Setting up logging configuration...")
        
        # Create logging directory
        os.makedirs("monitoring/logging", exist_ok=True)
        
        # Logging configuration
        log_config = {
            "version": 1,
            "disable_existing_loggers": False,
            "formatters": {
                "standard": {
                    "format": "%(asctime)s [%(levelname)s] %(name)s: %(message)s"
                },
                "json": {
                    "format": "%(asctime)s %(name)s %(levelname)s %(message)s",
                    "class": "pythonjsonlogger.jsonlogger.JsonFormatter"
                }
            },
            "handlers": {
                "console": {
                    "class": "logging.StreamHandler",
                    "level": "INFO",
                    "formatter": "standard",
                    "stream": "ext://sys.stdout"
                },
                "file": {
                    "class": "logging.handlers.RotatingFileHandler",
                    "level": "INFO",
                    "formatter": "json",
                    "filename": "logs/app.log",
                    "maxBytes": 10485760,
                    "backupCount": 5
                }
            },
            "loggers": {
                "": {
                    "handlers": ["console", "file"],
                    "level": "INFO",
                    "propagate": False
                }
            }
        }
        
        # Save logging config
        with open("monitoring/logging/logging_config.json", 'w') as f:
            json.dump(log_config, f, indent=2)
        
        self.monitoring_config["logging"] = {
            "config_file": "monitoring/logging/logging_config.json",
            "log_directory": "logs/",
            "status": "configured"
        }
        
        logger.info("✓ Logging configuration setup complete")
    
    def setup_health_check_scripts(self):
        """Setup health check monitoring scripts"""
        logger.info("Setting up health check scripts...")
        
        # Create monitoring scripts directory
        os.makedirs("monitoring/scripts", exist_ok=True)
        
        # Health check script
        health_check_script = '''#!/bin/bash
# Health check script for Rajasthan Voice Tour Guide

APP_URL=${HEALTH_CHECK_URL:-"http://localhost:8000"}
TIMEOUT=${HEALTH_CHECK_TIMEOUT:-10}

echo "Checking application health at $APP_URL/health"

# Check API health
if curl -f --max-time $TIMEOUT "$APP_URL/health" > /dev/null 2>&1; then
    echo "✓ Application is healthy"
    exit 0
else
    echo "✗ Application health check failed"
    exit 1
fi
'''
        
        # Save health check script
        health_script_path = "monitoring/scripts/health_check.sh"
        with open(health_script_path, 'w') as f:
            f.write(health_check_script)
        
        # Make executable
        os.chmod(health_script_path, 0o755)
        
        # Database health check
        db_health_script = '''#!/bin/bash
# Database health check script

DB_HOST=${DB_HOST:-"localhost"}
DB_PORT=${DB_PORT:-"5432"}
DB_NAME=${DB_NAME:-"rajasthan_tour"}

echo "Checking database connectivity to $DB_HOST:$DB_PORT"

# Check database connectivity
if pg_isready -h "$DB_HOST" -p "$DB_PORT" -d "$DB_NAME" > /dev/null 2>&1; then
    echo "✓ Database is accessible"
    exit 0
else
    echo "✗ Database connectivity check failed"
    exit 1
fi
'''
        
        # Save database health check script
        db_script_path = "monitoring/scripts/db_health_check.sh"
        with open(db_script_path, 'w') as f:
            f.write(db_health_script)
        
        # Make executable
        os.chmod(db_script_path, 0o755)
        
        logger.info("✓ Health check scripts setup complete")
    
    def generate_monitoring_documentation(self):
        """Generate monitoring documentation"""
        logger.info("Generating monitoring documentation...")
        
        # Create docs directory
        os.makedirs("monitoring/docs", exist_ok=True)
        
        # Monitoring guide
        monitoring_guide = f"""# 📊 Monitoring Guide for Rajasthan Voice Tour Guide

## Overview
This guide provides instructions for setting up and using the monitoring infrastructure for the Rajasthan Voice Tour Guide application.

## Components

### Prometheus
- **Configuration File**: {self.monitoring_config['prometheus'].get('config_file', 'N/A')}
- **Metrics Endpoint**: /metrics
- **Scraping Interval**: 15 seconds

### Grafana
- **Dashboards Directory**: {self.monitoring_config['grafana'].get('dashboards_dir', 'N/A')}
- **Main Dashboard**: {self.monitoring_config['grafana'].get('main_dashboard', 'N/A')}

### Alerting
- **Rules File**: {self.monitoring_config['alerting'].get('rules_file', 'N/A')}
- **Notification Channels**: Email, Slack, PagerDuty

### Logging
- **Configuration**: {self.monitoring_config['logging'].get('config_file', 'N/A')}
- **Log Directory**: {self.monitoring_config['logging'].get('log_directory', 'N/A')}

## Setup Instructions

1. **Start Prometheus**:
   ```bash
   prometheus --config.file={self.monitoring_config['prometheus'].get('config_file', 'prometheus.yml')}
   ```

2. **Start Grafana**:
   ```bash
   grafana-server
   ```

3. **Configure Alertmanager**:
   Set up notification channels in Alertmanager configuration.

4. **Enable Application Metrics**:
   Ensure the application exposes metrics at /metrics endpoint.

## Key Metrics to Monitor

- API Response Time (< 200ms for 95th percentile)
- Error Rate (< 1%)
- Database Connection Pool Usage (< 80%)
- Memory Usage (< 70%)
- CPU Usage (< 70%)
- Active User Sessions
- Feature Usage Statistics

## Alert Thresholds

- **Critical**: Error rate > 1% for 1 minute
- **Warning**: Response time > 500ms for 2 minutes
- **Info**: High memory usage > 80%

## Troubleshooting

If monitoring components fail to start:
1. Check configuration file syntax
2. Verify network connectivity to monitored services
3. Ensure required ports are available
4. Check system resource availability

For more detailed information, refer to the individual component documentation.
"""
        
        # Save monitoring guide
        with open("monitoring/docs/monitoring_guide.md", 'w') as f:
            f.write(monitoring_guide)
        
        logger.info("✓ Monitoring documentation generated")
    
    def run_complete_setup(self) -> Dict[str, Any]:
        """Run complete monitoring setup"""
        logger.info("Starting complete monitoring setup...")
        
        try:
            # Run all setup functions
            self.setup_prometheus_config()
            self.setup_grafana_dashboards()
            self.setup_alerting_rules()
            self.setup_logging_configuration()
            self.setup_health_check_scripts()
            self.generate_monitoring_documentation()
            
            # Generate final configuration report
            report = {
                "setup_timestamp": datetime.now().isoformat(),
                "status": "SUCCESS",
                "components": self.monitoring_config,
                "directories_created": [
                    "monitoring/",
                    "monitoring/prometheus/",
                    "monitoring/grafana/",
                    "monitoring/grafana/dashboards/",
                    "monitoring/alerts/",
                    "monitoring/logging/",
                    "monitoring/scripts/",
                    "monitoring/docs/",
                    "logs/"
                ]
            }
            
            # Save setup report
            with open('monitoring_setup_report.json', 'w') as f:
                json.dump(report, f, indent=2)
            
            logger.info("🎉 Complete monitoring setup finished successfully!")
            return report
            
        except Exception as e:
            error_report = {
                "setup_timestamp": datetime.now().isoformat(),
                "status": "FAILED",
                "error": str(e),
                "components": self.monitoring_config
            }
            
            logger.error(f"❌ Monitoring setup failed: {e}")
            return error_report
    
    def print_setup_summary(self, report: Dict[str, Any]):
        """Print setup summary"""
        print("\n" + "="*70)
        print(" MONITORING SETUP SUMMARY")
        print("="*70)
        print(f"Status: {report['status']}")
        print(f"Timestamp: {report['setup_timestamp']}")
        
        if report['status'] == 'SUCCESS':
            print("\n✅ MONITORING INFRASTRUCTURE CONFIGURED")
            print("Components ready:")
            for component, config in report['components'].items():
                if config.get('status') == 'configured':
                    print(f"  ✓ {component.title()}")
            
            print(f"\n📁 Directories created:")
            for directory in report['directories_created']:
                print(f"  ✓ {directory}")
            
            print(f"\n📝 Documentation:")
            print(f"  ✓ Monitoring Guide: monitoring/docs/monitoring_guide.md")
            print(f"  ✓ Setup Report: monitoring_setup_report.json")
            
            print(f"\n🚀 NEXT STEPS:")
            print(f"  1. Start Prometheus: prometheus --config.file=monitoring/prometheus/prometheus.yml")
            print(f"  2. Start Grafana: grafana-server")
            print(f"  3. Configure Alertmanager for notifications")
            print(f"  4. Verify metrics are being collected")
        else:
            print(f"\n❌ SETUP FAILED")
            print(f"Error: {report['error']}")
            print(f"Check monitoring_setup_report.json for details")
        
        print("="*70)

def main():
    """Main function to run monitoring setup"""
    setup = LaunchMonitoringSetup()
    report = setup.run_complete_setup()
    setup.print_setup_summary(report)
    
    # Exit with appropriate code
    sys.exit(0 if report['status'] == 'SUCCESS' else 1)

if __name__ == '__main__':
    main()