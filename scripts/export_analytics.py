#!/usr/bin/env python3

"""
Analytics Export Script for Rajasthan Voice Tour Guide
Exports usage analytics and user behavior data for analysis
"""

import os
import sys
import json
import csv
import logging
from datetime import datetime, timedelta
from typing import Dict, List, Any
import argparse

# Add backend to path for imports
sys.path.append(os.path.join(os.path.dirname(__file__), '..', 'backend'))

try:
    import pandas as pd
    from sqlalchemy import create_engine, text
    from sqlalchemy.orm import sessionmaker
except ImportError:
    print("Required packages not installed. Please install: pandas, sqlalchemy, psycopg2")
    sys.exit(1)

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('analytics_export.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

class AnalyticsExporter:
    def __init__(self, database_url: str, output_dir: str):
        self.database_url = database_url
        self.output_dir = output_dir
        self.engine = create_engine(database_url)
        self.Session = sessionmaker(bind=self.engine)
        
        # Create output directory if it doesn't exist
        os.makedirs(output_dir, exist_ok=True)
        
    def export_user_analytics(self, days: int = 30) -> str:
        """Export user registration and activity data"""
        logger.info(f"Exporting user analytics for last {days} days")
        
        cutoff_date = datetime.now() - timedelta(days=days)
        
        queries = {
            'user_registrations': """
                SELECT 
                    DATE(created_at) as registration_date,
                    COUNT(*) as new_users
                FROM users 
                WHERE created_at >= :cutoff_date
                GROUP BY DATE(created_at)
                ORDER BY registration_date
            """,
            
            'active_users': """
                SELECT 
                    DATE(last_login) as activity_date,
                    COUNT(DISTINCT id) as active_users
                FROM users 
                WHERE last_login >= :cutoff_date
                GROUP BY DATE(last_login)
                ORDER BY activity_date
            """,
            
            'user_demographics': """
                SELECT 
                    country,
                    state,
                    COUNT(*) as user_count
                FROM users 
                WHERE created_at >= :cutoff_date
                GROUP BY country, state
                ORDER BY user_count DESC
            """
        }
        
        results = {}
        session = self.Session()
        
        try:
            for name, query in queries.items():
                result = session.execute(text(query), {'cutoff_date': cutoff_date})
                results[name] = [dict(row) for row in result]
                
            # Save to JSON
            filename = f"user_analytics_{datetime.now().strftime('%Y%m%d')}.json"
            filepath = os.path.join(self.output_dir, filename)
            
            with open(filepath, 'w') as f:
                json.dump(results, f, indent=2, default=str)
                
            logger.info(f"User analytics exported to {filepath}")
            return filepath
            
        finally:
            session.close()
    
    def export_poi_analytics(self, days: int = 30) -> str:
        """Export Points of Interest interaction data"""
        logger.info(f"Exporting POI analytics for last {days} days")
        
        cutoff_date = datetime.now() - timedelta(days=days)
        
        queries = {
            'poi_visits': """
                SELECT 
                    p.name as poi_name,
                    p.category,
                    COUNT(pv.id) as visit_count,
                    AVG(pv.duration) as avg_duration
                FROM pois p
                LEFT JOIN poi_visits pv ON p.id = pv.poi_id
                WHERE pv.visit_time >= :cutoff_date OR pv.visit_time IS NULL
                GROUP BY p.id, p.name, p.category
                ORDER BY visit_count DESC
                LIMIT 100
            """,
            
            'poi_ratings': """
                SELECT 
                    p.name as poi_name,
                    COUNT(r.id) as review_count,
                    AVG(r.rating) as avg_rating
                FROM pois p
                LEFT JOIN reviews r ON p.id = r.poi_id
                WHERE r.created_at >= :cutoff_date OR r.created_at IS NULL
                GROUP BY p.id, p.name
                ORDER BY avg_rating DESC
                LIMIT 100
            """
        }
        
        results = {}
        session = self.Session()
        
        try:
            for name, query in queries.items():
                result = session.execute(text(query), {'cutoff_date': cutoff_date})
                results[name] = [dict(row) for row in result]
                
            # Save to JSON
            filename = f"poi_analytics_{datetime.now().strftime('%Y%m%d')}.json"
            filepath = os.path.join(self.output_dir, filename)
            
            with open(filepath, 'w') as f:
                json.dump(results, f, indent=2, default=str)
                
            logger.info(f"POI analytics exported to {filepath}")
            return filepath
            
        finally:
            session.close()
    
    def export_app_usage_analytics(self, days: int = 30) -> str:
        """Export application usage patterns"""
        logger.info(f"Exporting app usage analytics for last {days} days")
        
        cutoff_date = datetime.now() - timedelta(days=days)
        
        queries = {
            'feature_usage': """
                SELECT 
                    feature_name,
                    COUNT(*) as usage_count,
                    DATE(created_at) as usage_date
                FROM feature_usage_logs 
                WHERE created_at >= :cutoff_date
                GROUP BY feature_name, DATE(created_at)
                ORDER BY usage_date, usage_count DESC
            """,
            
            'session_durations': """
                SELECT 
                    user_id,
                    session_start,
                    session_end,
                    EXTRACT(EPOCH FROM (session_end - session_start))/60 as duration_minutes
                FROM user_sessions 
                WHERE session_start >= :cutoff_date
                ORDER BY session_start
            """
        }
        
        results = {}
        session = self.Session()
        
        try:
            for name, query in queries.items():
                result = session.execute(text(query), {'cutoff_date': cutoff_date})
                results[name] = [dict(row) for row in result]
                
            # Save to JSON
            filename = f"app_usage_analytics_{datetime.now().strftime('%Y%m%d')}.json"
            filepath = os.path.join(self.output_dir, filename)
            
            with open(filepath, 'w') as f:
                json.dump(results, f, indent=2, default=str)
                
            logger.info(f"App usage analytics exported to {filepath}")
            return filepath
            
        finally:
            session.close()
    
    def export_to_csv(self, json_file: str) -> List[str]:
        """Convert JSON export to CSV format"""
        logger.info(f"Converting {json_file} to CSV format")
        
        with open(json_file, 'r') as f:
            data = json.load(f)
        
        csv_files = []
        
        for section_name, records in data.items():
            if not records:
                continue
                
            csv_filename = f"{os.path.splitext(json_file)[0]}_{section_name}.csv"
            csv_filepath = os.path.join(self.output_dir, csv_filename)
            
            # Get field names from first record
            fieldnames = list(records[0].keys()) if records else []
            
            with open(csv_filepath, 'w', newline='') as csvfile:
                writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
                writer.writeheader()
                
                for record in records:
                    writer.writerow(record)
            
            csv_files.append(csv_filepath)
            logger.info(f"CSV file created: {csv_filepath}")
        
        return csv_files
    
    def generate_summary_report(self, export_files: List[str]) -> str:
        """Generate a summary report of the analytics export"""
        logger.info("Generating summary report")
        
        report_data = {
            'export_date': datetime.now().isoformat(),
            'exported_files': export_files,
            'total_files': len(export_files)
        }
        
        report_filename = f"analytics_summary_{datetime.now().strftime('%Y%m%d')}.json"
        report_filepath = os.path.join(self.output_dir, report_filename)
        
        with open(report_filepath, 'w') as f:
            json.dump(report_data, f, indent=2)
            
        logger.info(f"Summary report generated: {report_filepath}")
        return report_filepath

def main():
    parser = argparse.ArgumentParser(description='Export Rajasthan Voice Tour Guide Analytics')
    parser.add_argument('--days', type=int, default=30, help='Number of days to export (default: 30)')
    parser.add_argument('--output-dir', default='./analytics_exports', help='Output directory (default: ./analytics_exports)')
    parser.add_argument('--database-url', required=True, help='Database URL')
    parser.add_argument('--format', choices=['json', 'csv', 'both'], default='both', help='Export format (default: both)')
    parser.add_argument('--sections', nargs='+', default=['users', 'pois', 'usage'], 
                       help='Sections to export: users, pois, usage (default: all)')
    
    args = parser.parse_args()
    
    try:
        exporter = AnalyticsExporter(args.database_url, args.output_dir)
        exported_files = []
        
        # Export user analytics
        if 'users' in args.sections:
            user_file = exporter.export_user_analytics(args.days)
            exported_files.append(user_file)
            
            if args.format in ['csv', 'both']:
                csv_files = exporter.export_to_csv(user_file)
                exported_files.extend(csv_files)
        
        # Export POI analytics
        if 'pois' in args.sections:
            poi_file = exporter.export_poi_analytics(args.days)
            exported_files.append(poi_file)
            
            if args.format in ['csv', 'both']:
                csv_files = exporter.export_to_csv(poi_file)
                exported_files.extend(csv_files)
        
        # Export app usage analytics
        if 'usage' in args.sections:
            usage_file = exporter.export_app_usage_analytics(args.days)
            exported_files.append(usage_file)
            
            if args.format in ['csv', 'both']:
                csv_files = exporter.export_to_csv(usage_file)
                exported_files.extend(csv_files)
        
        # Generate summary report
        summary_file = exporter.generate_summary_report(exported_files)
        exported_files.append(summary_file)
        
        logger.info("Analytics export completed successfully!")
        logger.info(f"Exported files: {', '.join(exported_files)}")
        
    except Exception as e:
        logger.error(f"Analytics export failed: {str(e)}")
        sys.exit(1)

if __name__ == '__main__':
    main()