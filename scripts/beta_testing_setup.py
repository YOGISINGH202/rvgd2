#!/usr/bin/env python3
"""
Beta Testing Setup Script for Rajasthan Voice Tour Guide
Sets up beta testing infrastructure and manages beta tester invitations
"""

import os
import sys
import json
import csv
import logging
from datetime import datetime, timedelta
from typing import Dict, List, Any
import smtplib
import random
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
import sqlite3

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('beta_testing.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

class BetaTestingManager:
    def __init__(self, db_path: str = "beta_testers.db"):
        self.db_path = db_path
        self.init_database()
        
    def init_database(self):
        """Initialize the beta testers database"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS beta_testers (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                email TEXT UNIQUE NOT NULL,
                name TEXT,
                platform TEXT,  -- ios, android, web
                status TEXT DEFAULT 'invited',  -- invited, registered, active, completed
                invitation_date TIMESTAMP,
                registration_date TIMESTAMP,
                last_activity TIMESTAMP,
                feedback_score INTEGER,  -- 1-5 rating
                feedback_comments TEXT,
                device_info TEXT,
                location TEXT,
                test_group TEXT  -- a/b testing groups
            )
        ''')
        
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS beta_feedback (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                tester_id INTEGER,
                feature_name TEXT,
                rating INTEGER,  -- 1-5
                comments TEXT,
                screenshot_url TEXT,
                created_at TIMESTAMP,
                FOREIGN KEY (tester_id) REFERENCES beta_testers (id)
            )
        ''')
        
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS beta_invitations (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                email TEXT NOT NULL,
                invitation_token TEXT UNIQUE,
                sent_date TIMESTAMP,
                accepted_date TIMESTAMP,
                platform TEXT,
                status TEXT DEFAULT 'sent'  -- sent, accepted, expired
            )
        ''')
        
        conn.commit()
        conn.close()
        logger.info("Beta testing database initialized")
    
    def add_testers_from_csv(self, csv_file: str) -> int:
        """Add beta testers from CSV file"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        added_count = 0
        
        try:
            with open(csv_file, 'r') as file:
                reader = csv.DictReader(file)
                for row in reader:
                    try:
                        cursor.execute('''
                            INSERT OR IGNORE INTO beta_testers 
                            (email, name, platform, invitation_date, test_group)
                            VALUES (?, ?, ?, ?, ?)
                        ''', (
                            row.get('email'),
                            row.get('name'),
                            row.get('platform', 'mobile'),
                            datetime.now(),
                            random.choice(['A', 'B', 'C'])  # Test groups
                        ))
                        if cursor.rowcount > 0:
                            added_count += 1
                    except Exception as e:
                        logger.warning(f"Failed to add tester {row.get('email')}: {e}")
            
            conn.commit()
            logger.info(f"Added {added_count} beta testers from CSV")
            return added_count
            
        except Exception as e:
            logger.error(f"Failed to read CSV file: {e}")
            return 0
        finally:
            conn.close()
    
    def generate_invitation_token(self) -> str:
        """Generate a unique invitation token"""
        import uuid
        return str(uuid.uuid4())
    
    def send_beta_invitations(self, platform: str = None) -> int:
        """Send beta invitations to testers"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Get testers who haven't been invited yet
        if platform:
            query = '''
                SELECT id, email, name FROM beta_testers 
                WHERE status = 'invited' AND platform = ?
            '''
            cursor.execute(query, (platform,))
        else:
            query = '''
                SELECT id, email, name FROM beta_testers 
                WHERE status = 'invited'
            '''
            cursor.execute(query)
        
        testers = cursor.fetchall()
        sent_count = 0
        
        for tester_id, email, name in testers:
            try:
                # Generate invitation token
                token = self.generate_invitation_token()
                
                # Store invitation
                cursor.execute('''
                    INSERT INTO beta_invitations 
                    (email, invitation_token, sent_date, platform, status)
                    VALUES (?, ?, ?, ?, ?)
                ''', (email, token, datetime.now(), platform or 'mobile', 'sent'))
                
                # Update tester status
                cursor.execute('''
                    UPDATE beta_testers 
                    SET status = 'invited' 
                    WHERE id = ?
                ''', (tester_id,))
                
                # Send email (simulated)
                self.send_invitation_email(email, name, token, platform or 'mobile')
                sent_count += 1
                
            except Exception as e:
                logger.error(f"Failed to send invitation to {email}: {e}")
        
        conn.commit()
        conn.close()
        
        logger.info(f"Sent {sent_count} beta invitations")
        return sent_count
    
    def send_invitation_email(self, email: str, name: str, token: str, platform: str):
        """Send beta invitation email"""
        # In a real implementation, this would use SMTP
        logger.info(f"Sending invitation to {email} for {platform} platform")
        
        # Create email content
        subject = "You're Invited: Rajasthan Voice Tour Guide Beta Test"
        
        body = f"""
        Dear {name or 'Valued Tester'},
        
        Thank you for your interest in beta testing the Rajasthan Voice Tour Guide!
        
        You've been selected to be part of our exclusive beta testing program. As a beta tester, 
        you'll get early access to our innovative travel companion app and help shape its final features.
        
        Key Features You'll Test:
        • AI-powered voice assistant for natural conversations
        • Offline audio guides for seamless exploration
        • Location-based discovery of points of interest
        • Personalized recommendations based on your preferences
        • Social sharing to connect with fellow travelers
        • Gamification with badges and achievements
        • Safety features including SOS emergency alerts
        
        To get started:
        1. Download the app using this link: https://beta.rajasthan-tour.com/download/{token}
        2. Use the beta code: {token[:8].upper()}
        3. Explore the app and share your feedback
        
        Beta Testing Timeline:
        - Start Date: {datetime.now().strftime('%B %d, %Y')}
        - Duration: 4 weeks
        - Feedback Deadline: {(datetime.now() + timedelta(weeks=4)).strftime('%B %d, %Y')}
        
        How to Provide Feedback:
        • Use the in-app feedback button
        • Complete weekly surveys
        • Join our beta tester community: https://community.rajasthan-tour.com/beta
        
        As a thank you for your participation, you'll receive:
        • Exclusive access to premium features during beta
        • Early access to future updates
        • Recognition in our beta tester hall of fame
        • Chance to win a free trip to Rajasthan
        
        If you have any questions, please contact our beta support team at beta-support@rajasthan-tour.com.
        
        Thank you for helping us create an amazing travel experience!
        
        Best regards,
        The Rajasthan Voice Tour Guide Team
        """
        
        # In real implementation, send via SMTP
        logger.info(f"Email prepared for {email}")
    
    def track_tester_activity(self, tester_id: int, activity: str):
        """Track tester activity"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            UPDATE beta_testers 
            SET last_activity = ?, status = 'active'
            WHERE id = ?
        ''', (datetime.now(), tester_id))
        
        conn.commit()
        conn.close()
        logger.info(f"Tracked activity for tester {tester_id}: {activity}")
    
    def collect_feedback(self, tester_id: int, feature_name: str, rating: int, comments: str = None, screenshot_url: str = None):
        """Collect feedback from beta tester"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            INSERT INTO beta_feedback 
            (tester_id, feature_name, rating, comments, screenshot_url, created_at)
            VALUES (?, ?, ?, ?, ?, ?)
        ''', (tester_id, feature_name, rating, comments, screenshot_url, datetime.now()))
        
        conn.commit()
        conn.close()
        logger.info(f"Collected feedback from tester {tester_id} for {feature_name}")
    
    def generate_beta_report(self) -> Dict[str, Any]:
        """Generate beta testing report"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Get overall statistics
        cursor.execute("SELECT COUNT(*) FROM beta_testers")
        total_testers = cursor.fetchone()[0]
        
        cursor.execute("SELECT COUNT(*) FROM beta_testers WHERE status = 'active'")
        active_testers = cursor.fetchone()[0]
        
        cursor.execute("SELECT COUNT(*) FROM beta_feedback")
        total_feedback = cursor.fetchone()[0]
        
        # Get average feedback rating
        cursor.execute("SELECT AVG(rating) FROM beta_feedback")
        avg_rating = cursor.fetchone()[0]
        
        # Get feedback by feature
        cursor.execute('''
            SELECT feature_name, COUNT(*) as count, AVG(rating) as avg_rating
            FROM beta_feedback 
            GROUP BY feature_name 
            ORDER BY count DESC
        ''')
        feature_feedback = cursor.fetchall()
        
        # Get platform distribution
        cursor.execute('''
            SELECT platform, COUNT(*) as count
            FROM beta_testers 
            GROUP BY platform
        ''')
        platform_distribution = cursor.fetchall()
        
        report = {
            "generated_at": datetime.now().isoformat(),
            "summary": {
                "total_testers": total_testers,
                "active_testers": active_testers,
                "total_feedback": total_feedback,
                "average_rating": round(avg_rating or 0, 2)
            },
            "feature_feedback": [
                {
                    "feature": row[0],
                    "feedback_count": row[1],
                    "average_rating": round(row[2] or 0, 2)
                }
                for row in feature_feedback
            ],
            "platform_distribution": [
                {
                    "platform": row[0],
                    "count": row[1]
                }
                for row in platform_distribution
            ]
        }
        
        conn.close()
        
        # Save report to file
        with open('beta_testing_report.json', 'w') as f:
            json.dump(report, f, indent=2)
        
        logger.info("Beta testing report generated")
        return report

def main():
    """Main function to run beta testing setup"""
    manager = BetaTestingManager()
    
    # Example usage:
    # Add testers from CSV
    # manager.add_testers_from_csv('beta_testers.csv')
    
    # Send invitations
    # manager.send_beta_invitations('ios')
    # manager.send_beta_invitations('android')
    
    # Generate report
    # report = manager.generate_beta_report()
    # print(json.dumps(report, indent=2))
    
    logger.info("Beta testing setup complete")

if __name__ == '__main__':
    main()