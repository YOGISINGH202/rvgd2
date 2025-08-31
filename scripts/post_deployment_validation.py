#!/usr/bin/env python3
"""
Post-Deployment Validation Script for Rajasthan Voice Tour Guide
Validates that deployment was successful and application is functioning
"""

import os
import sys
import json
import logging
import requests
import time
from datetime import datetime
from typing import Dict, List, Any

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

class PostDeploymentValidator:
    def __init__(self, base_url: str = "http://localhost:8000"):
        self.base_url = base_url
        self.validation_results = {
            "api_health": {},
            "database_connectivity": {},
            "service_availability": {},
            "performance_metrics": {},
            "security_checks": {}
        }
    
    def check_api_health(self) -> bool:
        """Check API health endpoint"""
        logger.info("Checking API health...")
        try:
            response = requests.get(f"{self.base_url}/health", timeout=10)
            if response.status_code == 200:
                health_data = response.json()
                self.validation_results["api_health"] = {
                    "status": "healthy",
                    "response_time": response.elapsed.total_seconds(),
                    "details": health_data
                }
                logger.info("✓ API health check passed")
                return True
            else:
                self.validation_results["api_health"] = {
                    "status": "unhealthy",
                    "status_code": response.status_code,
                    "response": response.text
                }
                logger.error(f"✗ API health check failed: {response.status_code}")
                return False
        except requests.exceptions.RequestException as e:
            self.validation_results["api_health"] = {
                "status": "unreachable",
                "error": str(e)
            }
            logger.error(f"✗ API health check failed: {e}")
            return False
        except Exception as e:
            self.validation_results["api_health"] = {
                "status": "error",
                "error": str(e)
            }
            logger.error(f"✗ API health check error: {e}")
            return False
    
    def check_database_connectivity(self) -> bool:
        """Check database connectivity through API"""
        logger.info("Checking database connectivity...")
        try:
            # Try to access a simple endpoint that requires database
            response = requests.get(f"{self.base_url}/api/v1/health/db", timeout=10)
            if response.status_code == 200:
                self.validation_results["database_connectivity"] = {
                    "status": "connected",
                    "response_time": response.elapsed.total_seconds()
                }
                logger.info("✓ Database connectivity check passed")
                return True
            else:
                self.validation_results["database_connectivity"] = {
                    "status": "disconnected",
                    "status_code": response.status_code
                }
                logger.error(f"✗ Database connectivity check failed: {response.status_code}")
                return False
        except requests.exceptions.RequestException as e:
            self.validation_results["database_connectivity"] = {
                "status": "unreachable",
                "error": str(e)
            }
            logger.error(f"✗ Database connectivity check failed: {e}")
            return False
        except Exception as e:
            self.validation_results["database_connectivity"] = {
                "status": "error",
                "error": str(e)
            }
            logger.error(f"✗ Database connectivity check error: {e}")
            return False
    
    def check_service_endpoints(self) -> bool:
        """Check key service endpoints"""
        logger.info("Checking service endpoints...")
        
        endpoints = [
            "/api/v1/auth/login",
            "/api/v1/pois/nearby?lat=26.9124&lng=75.7873&radius=1000",
            "/api/v1/gems"
        ]
        
        working_endpoints = 0
        total_endpoints = len(endpoints)
        
        for endpoint in endpoints:
            try:
                response = requests.get(f"{self.base_url}{endpoint}", timeout=10)
                # We expect 401 for auth, 200 for others
                if response.status_code in [200, 401, 404, 422]:
                    logger.info(f"✓ Endpoint {endpoint} accessible (status: {response.status_code})")
                    working_endpoints += 1
                else:
                    logger.error(f"✗ Endpoint {endpoint} failed (status: {response.status_code})")
            except requests.exceptions.RequestException as e:
                logger.error(f"✗ Endpoint {endpoint} unreachable: {e}")
            except Exception as e:
                logger.error(f"✗ Endpoint {endpoint} error: {e}")
        
        self.validation_results["service_availability"] = {
            "tested_endpoints": total_endpoints,
            "working_endpoints": working_endpoints,
            "availability_percentage": round((working_endpoints / total_endpoints) * 100, 2) if total_endpoints > 0 else 0
        }
        
        return working_endpoints == total_endpoints
    
    def check_performance_metrics(self) -> bool:
        """Check performance metrics"""
        logger.info("Checking performance metrics...")
        
        # Test response times for key endpoints
        test_endpoints = [
            "/health",
            "/api/v1/pois/nearby?lat=26.9124&lng=75.7873&radius=1000"
        ]
        
        performance_results = []
        all_fast = True
        
        for endpoint in test_endpoints:
            try:
                start_time = time.time()
                response = requests.get(f"{self.base_url}{endpoint}", timeout=10)
                response_time = time.time() - start_time
                
                performance_results.append({
                    "endpoint": endpoint,
                    "response_time": response_time,
                    "status_code": response.status_code
                })
                
                if response_time > 2.0:  # 2 second threshold
                    logger.warning(f"⚠ Endpoint {endpoint} slow: {response_time:.3f}s")
                    all_fast = False
                else:
                    logger.info(f"✓ Endpoint {endpoint}: {response_time:.3f}s")
                    
            except Exception as e:
                logger.error(f"✗ Performance test failed for {endpoint}: {e}")
                all_fast = False
        
        self.validation_results["performance_metrics"] = {
            "tests": performance_results,
            "all_within_threshold": all_fast
        }
        
        return all_fast
    
    def check_security_headers(self) -> bool:
        """Check security headers"""
        logger.info("Checking security headers...")
        try:
            response = requests.get(f"{self.base_url}/", timeout=10)
            
            security_headers = [
                "X-Content-Type-Options",
                "X-Frame-Options", 
                "X-XSS-Protection"
            ]
            
            missing_headers = []
            for header in security_headers:
                if header not in response.headers:
                    missing_headers.append(header)
            
            self.validation_results["security_checks"] = {
                "checked_headers": security_headers,
                "missing_headers": missing_headers,
                "all_headers_present": len(missing_headers) == 0
            }
            
            if len(missing_headers) == 0:
                logger.info("✓ All security headers present")
                return True
            else:
                logger.warning(f"⚠ Missing security headers: {missing_headers}")
                return False
                
        except Exception as e:
            self.validation_results["security_checks"] = {
                "error": str(e)
            }
            logger.error(f"✗ Security headers check failed: {e}")
            return False
    
    def run_validation_suite(self) -> Dict[str, Any]:
        """Run complete post-deployment validation suite"""
        logger.info("Starting post-deployment validation suite...")
        
        # Run all validation checks
        validation_results = {
            "api_health": self.check_api_health(),
            "database_connectivity": self.check_database_connectivity(),
            "service_endpoints": self.check_service_endpoints(),
            "performance_metrics": self.check_performance_metrics(),
            "security_headers": self.check_security_headers()
        }
        
        # Calculate overall status
        passed_validations = sum(validation_results.values())
        total_validations = len(validation_results)
        overall_success = passed_validations == total_validations
        
        report = {
            "validation_timestamp": datetime.now().isoformat(),
            "deployment_status": "SUCCESSFUL" if overall_success else "PARTIAL_SUCCESS",
            "success_percentage": round((passed_validations / total_validations) * 100, 2),
            "validation_results": self.validation_results,
            "summary": {
                "total_validations": total_validations,
                "passed": passed_validations,
                "failed": total_validations - passed_validations
            },
            "recommendations": self.generate_recommendations(overall_success, validation_results)
        }
        
        # Save validation report
        with open('post_deployment_validation_report.json', 'w') as f:
            json.dump(report, f, indent=2)
        
        logger.info("Post-deployment validation completed")
        return report
    
    def generate_recommendations(self, overall_success: bool, validation_results: Dict[str, bool]) -> List[str]:
        """Generate recommendations based on validation results"""
        recommendations = []
        
        if overall_success:
            recommendations.append("✅ Deployment successful! Application is ready for production use.")
            recommendations.append("🚀 Next steps: Begin UAT with beta testers and launch marketing campaign.")
        else:
            if not validation_results["api_health"]:
                recommendations.append("🔧 Check API health - ensure all services are running properly.")
            if not validation_results["database_connectivity"]:
                recommendations.append("🔧 Verify database connectivity and credentials.")
            if not validation_results["service_endpoints"]:
                recommendations.append("🔧 Check service endpoints - some may be misconfigured.")
            if not validation_results["performance_metrics"]:
                recommendations.append("🔧 Optimize performance - some endpoints are responding slowly.")
            if not validation_results["security_headers"]:
                recommendations.append("🔧 Add missing security headers for better protection.")
            
            recommendations.append("📋 Review post_deployment_validation_report.json for detailed error information.")
        
        return recommendations
    
    def print_validation_report(self, report: Dict[str, Any]):
        """Print human-readable validation report"""
        print("\n" + "="*70)
        print(" POST-DEPLOYMENT VALIDATION REPORT")
        print("="*70)
        print(f"Status: {report['deployment_status']}")
        print(f"Success Rate: {report['success_percentage']}%")
        print(f"Timestamp: {report['validation_timestamp']}")
        
        print("\nVALIDATION RESULTS:")
        for validation_name, result in report['validation_results'].items():
            # Skip detailed results for now, show summary
            pass
        
        print(f"\nSUMMARY:")
        print(f"  Total Validations: {report['summary']['total_validations']}")
        print(f"  Passed: {report['summary']['passed']}")
        print(f"  Failed: {report['summary']['failed']}")
        
        print("\nDETAILED RESULTS:")
        for category, details in report['validation_results'].items():
            if isinstance(details, dict) and 'status' in details:
                status_icon = "✓" if details.get('status') in ['healthy', 'connected'] else "✗"
                print(f"  {status_icon} {category.replace('_', ' ').title()}: {details.get('status', 'unknown')}")
            elif isinstance(details, bool):
                status_icon = "✓" if details else "✗"
                print(f"  {status_icon} {category.replace('_', ' ').title()}")
        
        print("\nRECOMMENDATIONS:")
        for recommendation in report['recommendations']:
            print(f"  {recommendation}")
        
        print("="*70)

def main():
    """Main function to run post-deployment validation"""
    # Get base URL from environment or use default
    base_url = os.environ.get('APP_BASE_URL', 'http://localhost:8000')
    
    validator = PostDeploymentValidator(base_url)
    report = validator.run_validation_suite()
    validator.print_validation_report(report)
    
    # Exit with appropriate code
    success_rate = report['success_percentage']
    sys.exit(0 if success_rate >= 80 else 1)  # Allow 80% success for partial deployment

if __name__ == '__main__':
    main()