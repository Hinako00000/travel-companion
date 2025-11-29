"""
Configuration loader for Travel Companion
Loads user profiles and location contexts from YAML files
"""

import os
import yaml
from typing import Dict, Any, Optional
from pathlib import Path

class ConfigLoader:
    def __init__(self, config_dir: Optional[str] = None):
        if config_dir is None:
            config_dir = os.path.dirname(os.path.abspath(__file__))
        self.config_dir = Path(config_dir)
    
    def load_user_profile(self, profile_name: str = "user_profile") -> Dict[str, Any]:
        """Load user profile from YAML file"""
        profile_file = self.config_dir / f"{profile_name}.yaml"
        
        try:
            with open(profile_file, 'r', encoding='utf-8') as f:
                data = yaml.safe_load(f)
                return data.get('user_profile', {})
        except FileNotFoundError:
            return self._get_default_user_profile()
        except Exception as e:
            print(f"Error loading user profile: {e}")
            return self._get_default_user_profile()
    
    def load_location_context(self, location_name: str = "default_location") -> Dict[str, Any]:
        """Load location context from YAML file"""
        location_file = self.config_dir / "location_context.yaml"
        
        try:
            with open(location_file, 'r', encoding='utf-8') as f:
                data = yaml.safe_load(f)
                
                # Try to get specific location first, fall back to default
                if location_name != "default_location" and location_name in data.get('alternative_locations', {}):
                    return data['alternative_locations'][location_name]
                else:
                    return data.get('default_location', {})
                    
        except FileNotFoundError:
            return self._get_default_location_context()
        except Exception as e:
            print(f"Error loading location context: {e}")
            return self._get_default_location_context()
    
    def _get_default_user_profile(self) -> Dict[str, Any]:
        """Default user profile fallback"""
        return {
            "name": "Travel User",
            "preferences": {
                "food": ["Local cuisine", "Coffee"],
                "activities": ["Walking", "Cultural sites"],
                "budget_style": "Medium",
                "travel_style": "Moderate exploration",
                "language_skills": ["English (fluent)"]
            },
            "constraints": {
                "mobility": "Full",
                "dietary": "None"
            },
            "preferences_source": "default"
        }
    
    def _get_default_location_context(self) -> Dict[str, Any]:
        """Default location context fallback"""
        return {
            "current_location": {
                "city": "Tokyo",
                "country": "Japan",
                "timezone": "Asia/Tokyo",
                "currency": "JPY"
            },
            "travel_context": {
                "transport": {
                    "typical_taxi_rate": "¥320 base + ¥80/280m",
                    "typical_coffee_price": "¥300-500",
                    "typical_lunch_price": "¥800-1200"
                },
                "safety": {
                    "general_safety": "Very safe"
                }
            }
        }

# Global instance
config_loader = ConfigLoader()