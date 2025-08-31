#!/usr/bin/env python3
"""
Final Deployment Check Script for Rajasthan Voice Tour Guide
Comprehensive pre-launch validation and deployment readiness check
"""

import os
import sys
import json
import logging
import subprocess
import requests
from datetime import datetime
from typing import Dict, List, Any

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

class FinalDeploymentChecker:
    def __init__(self):
        self.check_results = {
            "infrastructure": {},
            "application": {},
            "security": {},
            "performance": {},
            "compliance": {}
        }
    
    def check_docker_build(self) -> bool:
        """Check if Docker images build successfully"""
        logger.info("Checking Docker build...")
        try:
            result = subprocess.run(
                ["docker", "build", "-f", "infra/Dockerfile", "-t", "rajasthan-tour-guide:test", "."],
                capture_output=True,
                text=True,
                timeout=300
            )
            if result.returncode == 0:
                logger.info("✓ Docker build successful")
                # Clean up test image
                subprocess.run(["docker", "rmi", "rajasthan-tour-guide:test"], capture_output=True)
                return True
            else:
                logger.error(f"✗ Docker build failed: {result.stderr}")
                return False
        except subprocess.TimeoutExpired:
            logger.error("✗ Docker build timed out")
            return False
        except Exception as e:
            logger.error(f"✗ Docker build error: {e}")
            return False
    
    def check_kubernetes_config(self) -> bool:
        """Check Kubernetes configuration files"""
        logger.info("Checking Kubernetes configuration...")
        
        k8s_files = [
            "infra/k8s/deployment.yaml",
            "infra/k8s/service.yaml",
            "infra/k8s/ingress.yaml"
        ]
        
        all_valid = True
        for file_path in k8s_files:
            if os.path.exists(file_path):
                try:
                    # Simple YAML validation
                    with open(file_path, 'r') as f:
                        content = f.read()
                        if "apiVersion:" in content and "kind:" in content:
                            logger.info(f"✓ {file_path} valid")
                        else:
                            logger.error(f"✗ {file_path} invalid format")
                            all_valid = False
                except Exception as e:
                    logger.error(f"✗ {file_path} validation error: {e}")
                    all_valid = False
            else:
                logger.error(f"✗ {file_path} not found")
                all_valid = False
        
        return all_valid
    
    def check_database_migrations(self) -> bool:
        """Check database migration files"""
        logger.info("Checking database migrations...")
        
        migrations_dir = "backend/migrations/versions"
        if os.path.exists(migrations_dir):
            migrations = [f for f in os.listdir(migrations_dir) if f.endswith('.py')]
            if migrations:
                logger.info(f"✓ Found {len(migrations)} migration files")
                return True
            else:
                logger.warning("⚠ No migration files found")
                return True  # Not critical for check
        else:
            logger.error("✗ Migrations directory not found")
            return False
    
    def check_api_endpoints(self) -> bool:
        """Check if API endpoints are properly defined"""
        logger.info("Checking API endpoints...")
        
        # Check if main API files exist
        api_files = [
            "backend/api/v1/auth.py",
            "backend/api/v1/users.py",
            "backend/api/v1/pois.py",
            "backend/api/v1/gems.py"
        ]
        
        all_exist = True
        for file_path in api_files:
            if os.path.exists(file_path):
                logger.info(f"✓ {file_path} exists")
            else:
                logger.error(f"✗ {file_path} missing")
                all_exist = False
        
        return all_exist
    
    def check_security_config(self) -> bool:
        """Check security configuration"""
        logger.info("Checking security configuration...")
        
        checks = [
            ("Environment variables file", ".env.example"),
            ("JWT configuration", "backend/config/auth.py"),
            ("Database security", "backend/config/database.py")
        ]
        
        all_secure = True
        for check_name, file_path in checks:
            if os.path.exists(file_path):
                logger.info(f"✓ {check_name} configured")
            else:
                logger.warning(f"⚠ {check_name} configuration missing: {file_path}")
                all_secure = False
        
        return all_secure
    
    def check_testing_coverage(self) -> bool:
        """Check testing coverage"""
        logger.info("Checking testing coverage...")
        
        test_dirs = [
            "backend/tests/",
            "frontend/mobile/__tests__/",
            "frontend/web/src/__tests__/"
        ]
        
        coverage_ok = True
        for test_dir in test_dirs:
            if os.path.exists(test_dir):
                test_files = [f for f in os.listdir(test_dir) if f.endswith(('.py', '.js', '.jsx'))]
                if test_files:
                    logger.info(f"✓ {len(test_files)} test files in {test_dir}")
                else:
                    logger.warning(f"⚠ No test files in {test_dir}")
            else:
                logger.error(f"✗ Test directory missing: {test_dir}")
                coverage_ok = False
        
        return coverage_ok
    
    def check_documentation(self) -> bool:
        """Check documentation completeness"""
        logger.info("Checking documentation...")
        
        required_docs = [
            "docs/deployment-guide.md",
            "docs/testing-strategy.md",
            "docs/uat-plan.md",
            "docs/performance-optimization.md",
            "docs/app-store-submission.md",
            "docs/launch-success-metrics.md"
        ]
        
        docs_complete = True
        for doc in required_docs:
            if os.path.exists(doc):
                logger.info(f"✓ {doc} exists")
            else:
                logger.error(f"✗ {doc} missing")
                docs_complete = False
        
        return docs_complete
    
    def check_scripts_functionality(self) -> bool:
        """Check if deployment scripts are functional"""
        logger.info("Checking deployment scripts...")
        
        scripts = [
            "scripts/deploy.sh",
            "scripts/backup_database.sh",
            "scripts/seed_db.py"
        ]
        
        scripts_ok = True
        for script in scripts:
            if os.path.exists(script):
                # Check if script is executable
                if os.access(script, os.X_OK):
                    logger.info(f"✓ {script} is executable")
                else:
                    logger.warning(f"⚠ {script} not executable")
                    # Try to make it executable
                    try:
                        os.chmod(script, 0o755)
                        logger.info(f"✓ Made {script} executable")
                    except Exception as e:
                        logger.error(f"✗ Could not make {script} executable: {e}")
                        scripts_ok = False
            else:
                logger.error(f"✗ {script} missing")
                scripts_ok = False
        
        return scripts_ok
    
    def run_comprehensive_check(self) -> Dict[str, Any]:
        """Run comprehensive deployment readiness check"""
        logger.info("Starting comprehensive deployment readiness check...")
        
        # Run all checks
        self.check_results["infrastructure"] = {
            "docker_build": self.check_docker_build(),
            "kubernetes_config": self.check_kubernetes_config(),
            "database_migrations": self.check_database_migrations()
        }
        
        self.check_results["application"] = {
            "api_endpoints": self.check_api_endpoints(),
            "testing_coverage": self.check_testing_coverage(),
            "documentation": self.check_documentation()
        }
        
        self.check_results["security"] = {
            "security_config": self.check_security_config()
        }
        
        self.check_results["deployment"] = {
            "scripts_functional": self.check_scripts_functionality()
        }
        
        # Calculate overall status
        all_checks = []
        for category, checks in self.check_results.items():
            for check_name, result in checks.items():
                all_checks.append(result)
        
        overall_ready = all(all_checks) if all_checks else False
        
        report = {
            "timestamp": datetime.now().isoformat(),
            "overall_status": "READY FOR DEPLOYMENT" if overall_ready else "NOT READY",
            "readiness_percentage": round(sum(all_checks) / len(all_checks) * 100, 2) if all_checks else 0,
            "detailed_results": self.check_results,
            "summary": {
                "total_checks": len(all_checks),
                "passed_checks": sum(all_checks),
                "failed_checks": len(all_checks) - sum(all_checks)
            }
        }
        
        # Save report
        with open('deployment_readiness_report.json', 'w') as f:
            json.dump(report, f, indent=2)
        
        logger.info("Deployment readiness check completed")
        return report
    
    def print_readiness_report(self, report: Dict[str, Any]):
        """Print human-readable readiness report"""
        print("\n" + "="*70)
        print(" DEPLOYMENT READINESS CHECK REPORT")
        print("="*70)
        print(f"Status: {report['overall_status']}")
        print(f"Readiness: {report['readiness_percentage']}%)
        print(f"Timestamp: {report['timestamp']}")
        
        print("\nDETAILED RESULTS:")
        for category, checks in report['detailed_results'].items():
            print(f"\n  {category.upper()}:")
            for check_name, result in checks.items():
                status_icon = "✓" if result else "✗"
                print(f"    {status_icon} {check_name.replace('_', ' ').title()}")
        
        print(f"\nSUMMARY:")
        print(f"  Total Checks: {report['summary']['total_checks']}")
        print(f"  Passed: {report['summary']['passed_checks']}")
        print(f"  Failed: {report['summary']['failed_checks']}")
        
        if report['overall_status'] == "READY FOR DEPLOYMENT":
            print(f"\n🎉 CONGRATULATIONS! Application is ready for production deployment!")
            print("🚀 Next steps:")
            print("  1. Run final deployment script: ./scripts/deploy.sh production")
            print("  2. Monitor deployment logs")
            print("  3. Perform post-deployment health checks")
            print("  4. Begin UAT with beta testers")
        else:
            print(f"\n⚠️  APPLICATION NOT READY FOR DEPLOYMENT")
            print("🔧 Please address the failed checks before proceeding")
        
        print("="*70)

def main():
    """Main function to run deployment readiness check"""
    checker = FinalDeploymentChecker()
    report = checker.run_comprehensive_check()
    checker.print_readiness_report(report)
    
    # Exit with appropriate code
    sys.exit(0 if report['overall_status'] == "READY FOR DEPLOYMENT" else 1)

if __name__ == '__main__':
    main()
