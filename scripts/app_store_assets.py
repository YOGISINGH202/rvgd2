#!/usr/bin/env python3
"""
App Store Assets Generator for Rajasthan Voice Tour Guide
Creates and manages app store assets for iOS and Android submission
"""

import os
import sys
import json
from PIL import Image, ImageDraw, ImageFont
import logging
from datetime import datetime

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class AppStoreAssetGenerator:
    def __init__(self, output_dir: str = "app_store_assets"):
        self.output_dir = output_dir
        os.makedirs(output_dir, exist_ok=True)
        
        # Define asset specifications
        self.ios_specs = {
            "app_icon": [
                {"size": 1024, "name": "AppIcon-1024x1024.png", "required": True}
            ],
            "screenshots": {
                "iphone_6_5": {"width": 1242, "height": 2688, "required": 6},  # iPhone 12 Pro Max
                "iphone_5_5": {"width": 1242, "height": 2208, "required": 6},  # iPhone 8 Plus
                "ipad_pro": {"width": 2048, "height": 2732, "required": 6},    # iPad Pro
                "app_store": {"width": 1200, "height": 600, "required": 1}     # App Store Banner
            }
        }
        
        self.android_specs = {
            "app_icon": [
                {"size": 512, "name": "play_store_icon.png", "required": True}
            ],
            "screenshots": {
                "phone": {"width": 1080, "height": 1920, "required": 5},       # Phone
                "tablet_7": {"width": 1200, "height": 1920, "required": 5},    # 7" Tablet
                "tablet_10": {"width": 1200, "height": 1920, "required": 5},   # 10" Tablet
                "feature_graphic": {"width": 1024, "height": 500, "required": 1} # Feature Graphic
            }
        }
    
    def generate_app_icon(self, platform: str = "ios"):
        """Generate app icon"""
        if platform == "ios":
            specs = self.ios_specs["app_icon"]
        else:
            specs = self.android_specs["app_icon"]
        
        for spec in specs:
            size = spec["size"]
            name = spec["name"]
            
            # Create a simple icon (in real implementation, use actual design)
            icon = Image.new('RGB', (size, size), color=(255, 140, 0))  # Rajasthan orange
            draw = ImageDraw.Draw(icon)
            
            # Draw a simple design (replace with actual logo)
            draw.rectangle([size//4, size//4, 3*size//4, 3*size//4], fill=(139, 69, 19))  # Brown
            
            # Save icon
            icon_path = os.path.join(self.output_dir, name)
            icon.save(icon_path, "PNG")
            logger.info(f"Generated {platform} app icon: {icon_path}")
    
    def generate_screenshots(self, platform: str = "ios"):
        """Generate placeholder screenshots"""
        if platform == "ios":
            specs = self.ios_specs["screenshots"]
        else:
            specs = self.android_specs["screenshots"]
        
        for screen_type, spec in specs.items():
            width = spec["width"]
            height = spec["height"]
            count = spec["required"]
            
            for i in range(1, count + 1):
                # Create screenshot
                screenshot = Image.new('RGB', (width, height), color=(245, 245, 245))
                draw = ImageDraw.Draw(screenshot)
                
                # Add title
                try:
                    # Try to use a system font
                    font = ImageFont.load_default()
                except:
                    font = ImageFont.load_default()
                
                # Draw UI elements based on screen type
                if "home" in screen_type.lower() or i == 1:
                    self.draw_home_screen(screenshot, draw, font)
                elif "explore" in screen_type.lower() or i == 2:
                    self.draw_explore_screen(screenshot, draw, font)
                elif "audio" in screen_type.lower() or i == 3:
                    self.draw_audio_screen(screenshot, draw, font)
                elif "social" in screen_type.lower() or i == 4:
                    self.draw_social_screen(screenshot, draw, font)
                elif "profile" in screen_type.lower() or i == 5:
                    self.draw_profile_screen(screenshot, draw, font)
                else:
                    self.draw_generic_screen(screenshot, draw, font)
                
                # Save screenshot
                filename = f"{platform}_{screen_type}_{i}.png"
                screenshot_path = os.path.join(self.output_dir, filename)
                screenshot.save(screenshot_path, "PNG")
                logger.info(f"Generated {platform} screenshot: {screenshot_path}")
    
    def draw_home_screen(self, img, draw, font):
        """Draw home screen layout"""
        width, height = img.size
        
        # Draw header
        draw.rectangle([0, 0, width, 80], fill=(255, 140, 0))
        draw.text((20, 30), "Rajasthan Voice Tour", fill=(255, 255, 255), font=font)
        
        # Draw featured content
        draw.rectangle([20, 100, width-20, 200], fill=(255, 255, 255), outline=(200, 200, 200))
        draw.text((30, 120), "Welcome to Rajasthan!", fill=(0, 0, 0), font=font)
        draw.text((30, 150), "Discover palaces, forts, and culture", fill=(100, 100, 100), font=font)
        
        # Draw navigation
        nav_items = ["Explore", "Social", "Itinerary", "Profile"]
        item_width = width // len(nav_items)
        for i, item in enumerate(nav_items):
            x = i * item_width
            draw.rectangle([x, height-80, x+item_width, height], fill=(240, 240, 240))
            draw.text((x+10, height-50), item, fill=(0, 0, 0), font=font)
    
    def draw_explore_screen(self, img, draw, font):
        """Draw explore screen layout"""
        width, height = img.size
        
        # Draw search bar
        draw.rectangle([20, 20, width-20, 70], fill=(255, 255, 255), outline=(200, 200, 200))
        draw.text((30, 35), "Search places...", fill=(150, 150, 150), font=font)
        
        # Draw POI cards
        for i in range(3):
            y = 90 + i * 120
            draw.rectangle([20, y, width-20, y+100], fill=(255, 255, 255), outline=(220, 220, 220))
            draw.text((30, y+20), f"POI {i+1}", fill=(0, 0, 0), font=font)
            draw.text((30, y+50), "Historical Site", fill=(100, 100, 100), font=font)
    
    def draw_audio_screen(self, img, draw, font):
        """Draw audio screen layout"""
        width, height = img.size
        
        # Draw audio player
        draw.rectangle([20, 100, width-20, 300], fill=(255, 255, 255), outline=(200, 200, 200))
        draw.ellipse([width//2-30, 180, width//2+30, 240], fill=(255, 140, 0))
        draw.text((width//2-15, 200), "▶", fill=(255, 255, 255), font=font)
        draw.text((30, 260), "Hawa Mahal Audio Guide", fill=(0, 0, 0), font=font)
    
    def draw_social_screen(self, img, draw, font):
        """Draw social screen layout"""
        width, height = img.size
        
        # Draw social feed
        for i in range(3):
            y = 20 + i * 150
            draw.rectangle([20, y, width-20, y+130], fill=(255, 255, 255), outline=(220, 220, 220))
            draw.text((30, y+20), f"User {i+1}", fill=(0, 0, 0), font=font)
            draw.text((30, y+50), f"Visited {['Amber Fort', 'City Palace', 'Lake Palace'][i]}", fill=(100, 100, 100), font=font)
    
    def draw_profile_screen(self, img, draw, font):
        """Draw profile screen layout"""
        width, height = img.size
        
        # Draw profile header
        draw.rectangle([0, 0, width, 150], fill=(255, 140, 0))
        draw.ellipse([width//2-40, 50, width//2+40, 130], fill=(255, 255, 255))
        draw.text((width//2-20, 80), "👤", fill=(0, 0, 0), font=font)
        draw.text((width//2-30, 140), "User Name", fill=(255, 255, 255), font=font)
        
        # Draw stats
        stats = [("POIs Visited", "24"), ("Badges", "12"), ("Friends", "42")]
        stat_width = width // len(stats)
        for i, (label, value) in enumerate(stats):
            x = i * stat_width
            draw.text((x+10, 170), label, fill=(0, 0, 0), font=font)
            draw.text((x+10, 190), value, fill=(255, 140, 0), font=font)
    
    def draw_generic_screen(self, img, draw, font):
        """Draw generic screen layout"""
        width, height = img.size
        draw.text((width//2-50, height//2), "App Screen", fill=(0, 0, 0), font=font)
    
    def generate_promo_video_script(self):
        """Generate promo video script"""
        script = """
        # Rajasthan Voice Tour Guide - Promo Video Script (60 seconds)
        
        ## Scene 1: Opening (0-5 seconds)
        VISUAL: Aerial view of majestic Rajasthan palaces and forts
        VOICEOVER: "Discover the magic of Rajasthan like never before..."
        TEXT: "Rajasthan Voice Tour Guide"
        
        ## Scene 2: App Introduction (5-15 seconds)
        VISUAL: Smartphone showing the app interface, user tapping on "Explore"
        VOICEOVER: "Your AI-powered travel companion for exploring palaces, forts, and cultural treasures."
        TEXT: "AI Voice Assistant • Offline Audio Guides"
        
        ## Scene 3: Core Features (15-35 seconds)
        VISUAL: Quick cuts showing:
        - Audio guide playing at Hawa Mahal
        - User interacting with voice assistant
        - Social feed with photos from other travelers
        - Itinerary planning interface
        - Safety SOS feature
        VOICEOVER: "Experience immersive audio guides, personalized recommendations, social sharing, and safety features - all in one app."
        TEXT: "Smart Discovery • Personalized Experience • Social Community"
        
        ## Scene 4: User Testimonial (35-45 seconds)
        VISUAL: Happy traveler using the app at a historical site
        VOICEOVER: "As featured by travelers worldwide."
        TEXT: "⭐⭐⭐⭐⭐ 'Incredible app! Made my Rajasthan trip unforgettable!'"
        
        ## Scene 5: Call to Action (45-60 seconds)
        VISUAL: App store badges and download screen
        VOICEOVER: "Download now and start your Rajasthan adventure today!"
        TEXT: "Available on App Store and Google Play"
        """
        
        script_path = os.path.join(self.output_dir, "promo_video_script.txt")
        with open(script_path, 'w') as f:
            f.write(script)
        
        logger.info(f"Generated promo video script: {script_path}")
    
    def generate_metadata_files(self):
        """Generate app store metadata files"""
        # iOS App Store metadata
        ios_metadata = {
            "app_name": "Rajasthan Voice Tour Guide",
            "subtitle": "Your AI-powered travel companion for Rajasthan",
            "description": """Discover the magic of Rajasthan with our innovative voice tour guide app. Experience palaces, forts, cultural sites, and hidden gems through immersive audio guides powered by artificial intelligence.

Key Features:
• AI-powered voice assistant for natural conversations
• Offline audio guides for seamless exploration
• Location-based discovery of points of interest
• Personalized recommendations based on your preferences
• Social sharing to connect with fellow travelers
• Gamification with badges and achievements
• Safety features including SOS emergency alerts
• Multilingual support for global travelers

Explore Jaipur's Hawa Mahal, Jodhpur's Mehrangarh Fort, Udaipur's Lake Palace, and hundreds of other incredible destinations. Whether you're a first-time visitor or a seasoned traveler, Rajasthan Voice Tour Guide enhances your journey with rich historical context, cultural insights, and local stories.""",
            "keywords": "tour guide, rajasthan, travel app, audio guide, voice assistant, cultural tourism, historical sites, travel companion, offline maps, local experiences",
            "privacy_url": "https://rajasthan-tour.com/privacy",
            "support_url": "https://rajasthan-tour.com/support"
        }
        
        # Android Play Store metadata
        android_metadata = {
            "app_name": "Rajasthan Voice Tour Guide - AI Travel Companion",
            "short_description": "Your intelligent voice tour guide for exploring Rajasthan's palaces, forts, and cultural treasures.",
            "full_description": """Embark on an extraordinary journey through Rajasthan with our cutting-edge voice tour guide app. Powered by artificial intelligence, this comprehensive travel companion transforms your exploration of palaces, forts, cultural sites, and hidden gems.

KEY FEATURES:
• AI Voice Assistant: Engage in natural conversations with our intelligent travel assistant
• Offline Audio Guides: Access rich audio content without internet connectivity
• Smart Discovery: Location-based recommendations tailored to your interests
• Personalized Experience: AI-driven suggestions based on your travel preferences
• Social Community: Share experiences and connect with fellow travelers
• Gamification System: Earn badges and climb leaderboards as you explore
• Safety Integration: SOS emergency features for peace of mind
• Multilingual Support: Content available in multiple languages

DISCOVER RAJASTHAN:
From Jaipur's magnificent Hawa Mahal to Jodhpur's imposing Mehrangarh Fort, Udaipur's romantic Lake Palace to Jaisalmer's golden fort in the desert – experience Rajasthan like never before. Our app covers hundreds of points of interest, from UNESCO World Heritage Sites to local hidden gems known only to insiders.

PERFECT FOR:
• First-time visitors seeking guided exploration
• Experienced travelers wanting deeper cultural insights
• Photography enthusiasts discovering scenic viewpoints
• Food lovers exploring local culinary traditions
• History buffs uncovering ancient stories and legends

Whether you're planning your trip, currently exploring Rajasthan, or reminiscing about your journey, Rajasthan Voice Tour Guide is your indispensable travel companion.""",
            "privacy_url": "https://rajasthan-tour.com/privacy",
            "terms_url": "https://rajasthan-tour.com/terms"
        }
        
        # Save metadata files
        ios_path = os.path.join(self.output_dir, "ios_metadata.json")
        android_path = os.path.join(self.output_dir, "android_metadata.json")
        
        with open(ios_path, 'w') as f:
            json.dump(ios_metadata, f, indent=2)
        
        with open(android_path, 'w') as f:
            json.dump(android_metadata, f, indent=2)
        
        logger.info(f"Generated metadata files: {ios_path}, {android_path}")
    
    def generate_all_assets(self):
        """Generate all app store assets"""
        logger.info("Generating all app store assets...")
        
        # Generate app icons
        self.generate_app_icon("ios")
        self.generate_app_icon("android")
        
        # Generate screenshots
        self.generate_screenshots("ios")
        self.generate_screenshots("android")
        
        # Generate promo materials
        self.generate_promo_video_script()
        self.generate_metadata_files()
        
        logger.info("All app store assets generated successfully!")

def main():
    """Main function to generate app store assets"""
    generator = AppStoreAssetGenerator()
    generator.generate_all_assets()

if __name__ == '__main__':
    main()