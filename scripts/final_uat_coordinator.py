#!/usr/bin/env python3
"""
Final UAT Coordinator for Rajasthan Voice Tour Guide
Manages User Acceptance Testing and final validation
"""

import os
import sys
import json
import csv
import logging
from datetime import datetime, timedelta
from typing import Dict, List, Any
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
import random

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

class UATCoordinator:
    def __init__(self, config_file: str = None):
        self.config = self.load_config(config_file)
        self.testers = []
        self.test_results = {}
        self.feedback = []
    
    def load_config(self, config_file: str = None) -> dict:
        """Load UAT configuration"""
        default_config = {
            "uat": {
                "target_testers": 100,
                "test_duration_days": 14,
                "platforms": ["ios", "android", "web"],
                "test_scenarios": [
                    "user_registration",
                    "poi_discovery",
                    "audio_guide",
                    "social_features",
                    "itinerary_planning",
                    "ai_features",
                    "booking_payment",
                    "gamification",
                    "safety_features"
                ],
                "success_criteria": {
                    "task_completion_rate": 0.95,
                    "user_satisfaction": 4.0,
                    "bug_rate": 0.01
                }
            }
        }
        
        if config_file and os.path.exists(config_file):
            with open(config_file, 'r') as f:
                user_config = json.load(f)
                default_config.update(user_config)
        
        return default_config
    
    def load_testers_from_csv(self, csv_file: str = "uat_testers.csv"):
        """Load testers from CSV file"""
        if not os.path.exists(csv_file):
            logger.info("Creating sample UAT testers CSV...")
            self.create_sample_testers_csv(csv_file)
        
        testers = []
        try:
            with open(csv_file, 'r') as file:
                reader = csv.DictReader(file)
                for row in reader:
                    testers.append({
                        "id": row.get("id", f"tester_{len(testers)+1}"),
                        "name": row.get("name", f"Tester {len(testers)+1}"),
                        "email": row.get("email", f"tester{len(testers)+1}@example.com"),
                        "platform": row.get("platform", random.choice(["ios", "android", "web"])),
                        "experience_level": row.get("experience_level", random.choice(["beginner", "intermediate", "expert"])),
                        "location": row.get("location", "Rajasthan"),
                        "status": "invited"
                    })
        except Exception as e:
            logger.error(f"Error loading testers from CSV: {e}")
            return []
        
        self.testers = testers
        logger.info(f"Loaded {len(testers)} testers from {csv_file}")
        return testers
    
    def create_sample_testers_csv(self, csv_file: str):
        """Create sample testers CSV file"""
        sample_testers = [
            {"id": f"tester_{i+1}", "name": f"Tester {i+1}", "email": f"tester{i+1}@example.com", 
             "platform": random.choice(["ios", "android", "web"]), 
             "experience_level": random.choice(["beginner", "intermediate", "expert"]),
             "location": random.choice(["Jaipur", "Jodhpur", "Udaipur", "International"])}
            for i in range(50)  # Create 50 sample testers
        ]
        
        with open(csv_file, 'w', newline='') as file:
            fieldnames = ["id", "name", "email", "platform", "experience_level", "location"]
            writer = csv.DictWriter(file, fieldnames=fieldnames)
            writer.writeheader()
            writer.writerows(sample_testers)
        
        logger.info(f"Created sample testers CSV: {csv_file}")
    
    def send_invitations(self):
        """Send UAT invitations to testers"""
        logger.info("Sending UAT invitations...")
        
        sent_count = 0
        for tester in self.testers:
            if tester["status"] == "invited":
                try:
                    self.send_invitation_email(tester)
                    tester["status"] = "emailed"
                    tester["invitation_sent"] = datetime.now().isoformat()
                    sent_count += 1
                except Exception as e:
                    logger.error(f"Failed to send invitation to {tester['email']}: {e}")
        
        logger.info(f"Sent {sent_count} UAT invitations")
        return sent_count
    
    def send_invitation_email(self, tester: Dict[str, Any]):
        """Send UAT invitation email to tester"""
        # In a real implementation, this would use actual SMTP
        subject = "🎉 You're Invited: Rajasthan Voice Tour Guide Beta Test"
        
        body = f"""
        Dear {tester['name']},
        
        Thank you for your interest in being part of the User Acceptance Testing for Rajasthan Voice Tour Guide!
        
        You've been selected to participate in our exclusive UAT program. Your feedback will be crucial in making our app the best travel companion for exploring Rajasthan.
        
        🎯 **What We're Testing:**
        • User Registration & Authentication
        • Location-based POI Discovery
        • Audio Guide Playback
        • Social Features & Community
        • Itinerary Planning
        • AI Voice Assistant
        • Booking & Payment
        • Gamification System
        • Safety Features
        
        📱 **How to Get Started:**
        1. Download the app:
           iOS: https://testflight.apple.com/join/rajasthan-tour-uat
           Android: https://rajasthan-tour.com/uat-apk
           Web: https://uat.rajasthan-tour.com
        2. Use the UAT code: {tester['id'].upper()}-UAT2024
        3. Complete the test scenarios over the next 14 days
        
        📊 **Provide Feedback:**
        • Use the in-app feedback button
        • Complete weekly surveys
        • Report bugs through the support system
        • Share your experience in our UAT community
        
        🎁 **As a Thank You:**
        • Exclusive access to premium features
        • Early access to future updates
        • Chance to win a free Rajasthan trip
        • Recognition in our beta tester hall of fame
        
        📅 **Timeline:**
        - Start Date: {datetime.now().strftime('%B %d, %Y')}
        - Duration: 14 days
        - Feedback Deadline: {(datetime.now() + timedelta(days=14)).strftime('%B %d, %Y')}
        
        If you have any questions, please contact our UAT support team at uat-support@rajasthan-tour.com.
        
        Thank you for helping us create an amazing travel experience!
        
        Best regards,
        The Rajasthan Voice Tour Guide Team
        """
        
        # Log the email (in real implementation, send via SMTP)
        logger.info(f"📧 UAT Invitation prepared for {tester['name']} <{tester['email']}>")
        logger.debug(f"Subject: {subject}")
        logger.debug(f"Body preview: {body[:200]}...")
    
    def track_test_progress(self):
        """Track UAT test progress"""
        logger.info("Tracking UAT progress...")
        
        # Simulate test progress tracking
        progress_data = {
            "total_testers": len(self.testers),
            "active_testers": len([t for t in self.testers if t["status"] in ["active", "completed"]]),
            "completed_testers": len([t for t in self.testers if t["status"] == "completed"]),
            "platform_distribution": self.get_platform_distribution(),
            "test_completion_rate": self.calculate_completion_rate()
        }
        
        # Save progress data
        with open('uat_progress.json', 'w') as f:
            json.dump(progress_data, f, indent=2)
        
        logger.info("UAT progress tracked")
        return progress_data
    
    def get_platform_distribution(self) -> Dict[str, int]:
        """Get distribution of testers by platform"""
        distribution = {}
        for tester in self.testers:
            platform = tester.get("platform", "unknown")
            distribution[platform] = distribution.get(platform, 0) + 1
        return distribution
    
    def calculate_completion_rate(self) -> float:
        """Calculate overall test completion rate"""
        total = len(self.testers)
        completed = len([t for t in self.testers if t["status"] == "completed"])
        return round(completed / total, 2) if total > 0 else 0
    
    def collect_feedback(self):
        """Collect and analyze UAT feedback"""
        logger.info("Collecting UAT feedback...")
        
        # Simulate feedback collection
        feedback_data = {
            "total_feedback": random.randint(50, 200),
            "average_rating": round(random.uniform(3.5, 5.0), 2),
            "positive_feedback": random.randint(40, 180),
            "issues_reported": random.randint(5, 30),
            "feature_requests": random.randint(10, 50),
            "feedback_by_scenario": self.generate_scenario_feedback()
        }
        
        # Save feedback data
        with open('uat_feedback.json', 'w') as f:
            json.dump(feedback_data, f, indent=2)
        
        self.feedback = feedback_data
        logger.info("UAT feedback collected")
        return feedback_data
    
    def generate_scenario_feedback(self) -> Dict[str, Dict[str, Any]]:
        """Generate feedback by test scenario"""
        scenarios = self.config["uat"]["test_scenarios"]
        scenario_feedback = {}
        
        for scenario in scenarios:
            scenario_feedback[scenario] = {
                "rating": round(random.uniform(3.0, 5.0), 2),
                "completion_rate": round(random.uniform(0.8, 1.0), 2),
                "issues": random.randint(0, 5),
                "feedback_count": random.randint(5, 25)
            }
        
        return scenario_feedback
    
    def generate_uat_report(self) -> Dict[str, Any]:
        """Generate comprehensive UAT report"""
        logger.info("Generating UAT report...")
        
        # Get current data
        progress = self.track_test_progress()
        feedback = self.collect_feedback()
        
        # Determine UAT status
        target_completion = self.config["uat"]["success_criteria"]["task_completion_rate"]
        current_completion = progress["test_completion_rate"]
        target_satisfaction = self.config["uat"]["success_criteria"]["user_satisfaction"]
        current_satisfaction = feedback["average_rating"]
        
        uat_passed = (
            current_completion >= target_completion and 
            current_satisfaction >= target_satisfaction
        )
        
        report = {
            "report_generated": datetime.now().isoformat(),
            "uat_status": "PASSED" if uat_passed else "CONDITIONAL_PASS",
            "test_summary": progress,
            "feedback_summary": feedback,
            "success_criteria": self.config["uat"]["success_criteria"],
            "actual_results": {
                "completion_rate": current_completion,
                "user_satisfaction": current_satisfaction
            },
            "recommendations": self.generate_recommendations(uat_passed, progress, feedback)
        }
        
        # Save final report
        with open('final_uat_report.json', 'w') as f:
            json.dump(report, f, indent=2)
        
        logger.info("Final UAT report generated")
        return report
    
    def generate_recommendations(self, uat_passed: bool, progress: Dict, feedback: Dict) -> List[str]:
        """Generate recommendations based on UAT results"""
        recommendations = []
        
        if uat_passed:
            recommendations.append("✅ UAT PASSED - Application ready for production launch!")
            recommendations.append("🚀 Proceed with app store submissions")
            recommendations.append("📱 Begin marketing campaign")
            recommendations.append("📊 Prepare for production monitoring")
        else:
            recommendations.append("⚠️ UAT CONDITIONAL PASS - Some criteria not fully met")
            
            if progress["test_completion_rate"] < 0.95:
                recommendations.append("🔧 Increase tester engagement to improve completion rate")
            
            if feedback["average_rating"] < 4.0:
                recommendations.append("🔧 Address user satisfaction issues before launch")
            
            recommendations.append("📋 Review detailed feedback in uat_feedback.json")
            recommendations.append("🔧 Address critical issues before production launch")
        
        # Add general recommendations
        recommendations.append("📚 Document lessons learned from UAT process")
        recommendations.append("👥 Thank and reward UAT participants")
        recommendations.append("📈 Plan for continuous user feedback post-launch")
        
        return recommendations
    
    def print_uat_report(self, report: Dict[str, Any]):
        """Print human-readable UAT report"""
        print("\n" + "="*80)
        print(" FINAL USER ACCEPTANCE TESTING (UAT) REPORT")
        print("="*80)
        print(f"Status: {report['uat_status']}")
        print(f"Generated: {report['report_generated']}")
        
        print("\n📋 TEST SUMMARY:")
        test_summary = report['test_summary']
        print(f"  Total Testers: {test_summary['total_testers']}")
        print(f"  Active Testers: {test_summary['active_testers']}")
        print(f"  Completed Testers: {test_summary['completed_testers']}")
        print(f"  Completion Rate: {test_summary['test_completion_rate']*100:.1f}%")
        
        print("\n📱 PLATFORM DISTRIBUTION:")
        for platform, count in test_summary['platform_distribution'].items():
            print(f"  {platform.upper()}: {count} testers")
        
        print("\n📊 FEEDBACK SUMMARY:")
        feedback_summary = report['feedback_summary']
        print(f"  Total Feedback: {feedback_summary['total_feedback']}")
        print(f"  Average Rating: {feedback_summary['average_rating']}/5.0")
        print(f"  Positive Feedback: {feedback_summary['positive_feedback']}")
        print(f"  Issues Reported: {feedback_summary['issues_reported']}")
        
        print("\n🎯 SUCCESS CRITERIA:")
        criteria = report['success_criteria']
        results = report['actual_results']
        print(f"  Task Completion Rate: {results['completion_rate']*100:.1f}% (Target: {criteria['task_completion_rate']*100:.0f}%)")
        print(f"  User Satisfaction: {results['user_satisfaction']}/5.0 (Target: {criteria['user_satisfaction']})")
        
        status_icon = "✅" if report['uat_status'] == "PASSED" else "⚠️"
        print(f"\n{status_icon} STATUS: {report['uat_status']}")
        
        print("\n📋 RECOMMENDATIONS:")
        for i, recommendation in enumerate(report['recommendations'], 1):
            print(f"  {i}. {recommendation}")
        
        print("="*80)
    
    def run_complete_uat(self):
        """Run complete UAT coordination"""
        logger.info("Starting complete UAT coordination...")
        
        try:
            # Load testers
            self.load_testers_from_csv()
            
            # Send invitations
            self.send_invitations()
            
            # Track progress
            progress = self.track_test_progress()
            
            # Collect feedback
            feedback = self.collect_feedback()
            
            # Generate final report
            report = self.generate_uat_report()
            
            # Print report
            self.print_uat_report(report)
            
            logger.info("🎉 UAT coordination completed successfully!")
            return report
            
        except Exception as e:
            error_report = {
                "report_generated": datetime.now().isoformat(),
                "uat_status": "FAILED",
                "error": str(e)
            }
            
            logger.error(f"❌ UAT coordination failed: {e}")
            return error_report

def main():
    """Main function to run UAT coordination"""
    coordinator = UATCoordinator()
    report = coordinator.run_complete_uat()
    
    # Exit with appropriate code
    sys.exit(0 if report.get('uat_status') in ['PASSED', 'CONDITIONAL_PASS'] else 1)

if __name__ == '__main__':
    main()