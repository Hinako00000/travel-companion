"""
Enhanced Universal Memory Travel Companion Tools
Production-ready MCP tools with AI integration and contextual awareness
"""

import os
import yaml
import json
import glob
import requests
import sys
from typing import List, Dict, Any, Optional
from datetime import datetime
from pathlib import Path

# Add config path for imports
config_path = os.path.join(os.path.dirname(__file__), '..', 'config')
sys.path.insert(0, config_path)

try:
    from config_loader import config_loader
    CONFIG_AVAILABLE = True
except ImportError:
    CONFIG_AVAILABLE = False
    config_loader = None

# Updated data directories for Universal Memory structure
# Use environment variable or default to relative path
UM_DATA_ROOT = os.getenv('UM_DATA_ROOT', os.path.abspath(os.path.join(os.path.dirname(__file__), '../../../../data/memory')))
STRUCTURED_DATA_DIR = os.path.join(UM_DATA_ROOT, "structured")
TRIPS_DIR = os.path.join(STRUCTURED_DATA_DIR, "travel", "trips")
TRANSACTIONS_DIR = os.path.join(STRUCTURED_DATA_DIR, "finance", "transactions")
GMAIL_DATA_DIR = os.path.join(STRUCTURED_DATA_DIR, "gmail")
LIMITLESS_DATA_DIR = os.path.join(STRUCTURED_DATA_DIR, "limitless")

def list_trips() -> List[Dict[str, Any]]:
    """List all trips from structured travel data."""
    trips = []
    
    # Ensure trips directory exists
    if not os.path.exists(TRIPS_DIR):
        os.makedirs(TRIPS_DIR, exist_ok=True)
        return trips
    
    # Find all trip YAML files
    trip_files = glob.glob(os.path.join(TRIPS_DIR, "trip_*.yaml"))
    
    for trip_file in trip_files:
        try:
            with open(trip_file, 'r', encoding='utf-8') as f:
                trip_data = yaml.safe_load(f)
                
            # Extract key information for listing
            trip_summary = {
                "id": trip_data.get("trip_id"),
                "title": trip_data.get("title", trip_data.get("destination", {}).get("city", "Unknown")),
                "destination": f"{trip_data.get('destination', {}).get('city', 'Unknown')}, {trip_data.get('destination', {}).get('country', 'Unknown')}",
                "start_date": trip_data.get("start_date"),
                "end_date": trip_data.get("end_date"),
                "status": trip_data.get("status", "unknown"),
                "budget_total": trip_data.get("budget", {}).get("total", 0),
                "currency": trip_data.get("budget", {}).get("currency", "USD"),
                "duration_days": trip_data.get("duration_days", 0)
            }
            trips.append(trip_summary)
            
        except Exception as e:
            print(f"Error loading trip file {trip_file}: {e}")
            continue
    
    # Sort by start date (most recent first)
    trips.sort(key=lambda x: x.get("start_date", ""), reverse=True)
    
    return trips

def get_trip_context(trip_id: str) -> Dict[str, Any]:
    """Get comprehensive context for a specific trip."""
    trip_file = os.path.join(TRIPS_DIR, f"{trip_id}.yaml")
    
    if not os.path.exists(trip_file):
        return {
            "error": f"Trip {trip_id} not found",
            "trip_id": trip_id
        }
    
    try:
        with open(trip_file, 'r', encoding='utf-8') as f:
            trip_data = yaml.safe_load(f)
        
        # Build comprehensive context
        context = {
            "trip_id": trip_id,
            "trip_data": trip_data,
            "destination": trip_data.get("destination", {}),
            "dates": {
                "start": trip_data.get("start_date"),
                "end": trip_data.get("end_date"),
                "duration": trip_data.get("duration_days")
            },
            "status": trip_data.get("status"),
            "travelers": trip_data.get("travelers", []),
            "preferences": trip_data.get("preferences", {}),
            "goals": trip_data.get("trip_goals", []),
            "must_see": trip_data.get("must_see_attractions", []),
            "constraints": trip_data.get("constraints", {}),
        }
        
        # Add recent transactions for this trip
        context["recent_transactions"] = get_trip_transactions(trip_id, limit=10)
        
        return context
        
    except Exception as e:
        return {
            "error": f"Error loading trip {trip_id}: {str(e)}",
            "trip_id": trip_id
        }

def get_trip_transactions(trip_id: str, limit: Optional[int] = None) -> List[Dict[str, Any]]:
    """Get transactions for a specific trip."""
    transactions = []
    
    if not os.path.exists(TRANSACTIONS_DIR):
        return transactions
    
    # Find all transaction files
    transaction_files = glob.glob(os.path.join(TRANSACTIONS_DIR, "tx_*.yaml"))
    
    for tx_file in transaction_files:
        try:
            with open(tx_file, 'r', encoding='utf-8') as f:
                tx_data = yaml.safe_load(f)
            
            # Filter by trip_id (exact match or null for unassigned transactions)
            if tx_data.get("trip_id") == trip_id:
                transactions.append(tx_data)
                
        except Exception as e:
            print(f"Error loading transaction file {tx_file}: {e}")
            continue
    
    # Sort by date (most recent first)
    transactions.sort(key=lambda x: x.get("date", ""), reverse=True)
    
    # Apply limit if specified
    if limit:
        transactions = transactions[:limit]
    
    return transactions

def calculate_budget_summary(trip_id: str) -> Dict[str, Any]:
    """Calculate real-time budget summary from trip data and transactions."""
    # Load trip data for budget plan
    trip_file = os.path.join(TRIPS_DIR, f"{trip_id}.yaml")
    
    if not os.path.exists(trip_file):
        return {"error": f"Trip {trip_id} not found"}
    
    try:
        with open(trip_file, 'r', encoding='utf-8') as f:
            trip_data = yaml.safe_load(f)
        
        planned_budget = trip_data.get("budget", {})
        planned_categories = planned_budget.get("categories", {})
        currency = planned_budget.get("currency", "USD")
        
        # Get all transactions for this trip
        transactions = get_trip_transactions(trip_id)
        
        # Calculate actual spending by category
        actual_spending = {
            "accommodation": 0,
            "food": 0,
            "transport": 0,
            "activities": 0,
            "shopping": 0,
            "other": 0
        }
        
        total_spent = 0
        
        for tx in transactions:
            amount = tx.get("amount", 0)
            category = tx.get("category", "other")
            
            # Map transaction categories to budget categories
            if category in actual_spending:
                actual_spending[category] += amount
            else:
                actual_spending["other"] += amount
                
            total_spent += amount
        
        # Calculate summary
        total_planned = planned_budget.get("total", 0)
        remaining = total_planned - total_spent
        
        # Build category breakdown
        category_breakdown = []
        for category, planned_amount in planned_categories.items():
            actual_amount = actual_spending.get(category, 0)
            remaining_amount = planned_amount - actual_amount
            
            category_breakdown.append({
                "name": category.title(),
                "planned": planned_amount,
                "actual": actual_amount,
                "remaining": remaining_amount,
                "percentage_used": round((actual_amount / planned_amount * 100) if planned_amount > 0 else 0, 1)
            })
        
        return {
            "trip_id": trip_id,
            "currency": currency,
            "total_planned": total_planned,
            "total_spent": total_spent,
            "total_remaining": remaining,
            "percentage_spent": round((total_spent / total_planned * 100) if total_planned > 0 else 0, 1),
            "categories": category_breakdown,
            "transaction_count": len(transactions),
            "last_updated": datetime.now().isoformat()
        }
        
    except Exception as e:
        return {"error": f"Error calculating budget for {trip_id}: {str(e)}"}

def get_trip_budget(trip_id: str) -> Dict[str, Any]:
    """Get comprehensive budget details for a trip."""
    return calculate_budget_summary(trip_id)

def get_user_context() -> Dict[str, Any]:
    """Get comprehensive user context for personalized AI responses."""
    
    # Try to load from config file first
    if CONFIG_AVAILABLE and config_loader:
        try:
            profile_data = config_loader.load_user_profile()
            
            # Build comprehensive user context from config
            user_context = {
                "profile": profile_data,
                "travel_history": {
                    "recent_trips": profile_data.get("past_trips", {}).get("recent", []),
                    "preferred_destinations": profile_data.get("past_trips", {}).get("favorite_destinations", []),
                    "travel_frequency": profile_data.get("past_trips", {}).get("typical_duration", "4-7 days")
                },
                "spending_patterns": {
                    "daily_budget_preference": profile_data.get("preferences", {}).get("budget_style", "Medium"),
                    "splurge_categories": ["Experiences", "Food"],
                    "save_categories": ["Transport", "Accommodation"]
                },
                "context_source": "config_file",
                "last_updated": datetime.now().isoformat()
            }
            
            return user_context
            
        except Exception as e:
            print(f"Error loading user config: {e}")
    
    # Fallback to default user context
    user_context = {
        "profile": {
            "name": "Travel User",
            "preferences": {
                "food": ["Local cuisine", "Coffee shops"],
                "activities": ["Museums", "Walking", "Cultural sites"],
                "budget_style": "Moderate",
                "travel_style": "Balanced exploration",
                "language_skills": ["English (fluent)"]
            },
            "constraints": {
                "dietary_restrictions": [],
                "mobility": "Full mobility",
                "time_constraints": "Flexible"
            }
        },
        "travel_history": {
            "recent_trips": [],
            "preferred_destinations": ["Popular destinations"],
            "travel_frequency": "Occasional traveler"
        },
        "spending_patterns": {
            "daily_budget_preference": "Medium",
            "splurge_categories": ["Experiences", "Food"],
            "save_categories": ["Transport", "Accommodation"]
        },
        "context_source": "default_fallback",
        "last_updated": datetime.now().isoformat()
    }
    
    return user_context

def get_location_context(location: Optional[str] = None) -> Dict[str, Any]:
    """Get current location context for location-aware AI responses."""
    
    # Try to load from config file first
    if CONFIG_AVAILABLE and config_loader:
        try:
            # Determine which location to load
            location_name = "default_location" if not location else location.lower().replace(" ", "_").replace(",", "")
            location_data = config_loader.load_location_context(location_name)
            
            # Add dynamic time
            if "current_location" in location_data:
                location_data["current_location"]["local_time"] = datetime.now().strftime("%H:%M")
            
            return location_data
            
        except Exception as e:
            print(f"Error loading location config: {e}")
    
    # Fallback to default location context
    if not location:
        location = "Tokyo, Japan"
    
    location_context = {
        "current_location": {
            "city": "Tokyo",
            "country": "Japan",
            "timezone": "Asia/Tokyo",
            "local_time": datetime.now().strftime("%H:%M"),
            "weather": "Cloudy, 15°C"
        },
        "local_info": {
            "currency": "JPY",
            "language": "Japanese",
            "tipping_culture": "No tipping expected",
            "business_hours": "Most shops 10:00-20:00",
            "peak_hours": "Rush hour: 7:30-9:30, 17:30-19:30"
        },
        "travel_context": {
            "transport": {
                "typical_taxi_rate": "¥320 base + ¥80/280m",
                "typical_coffee_price": "¥300-500",
                "typical_lunch_price": "¥800-1200"
            },
            "safety": {
                "general_safety": "Very safe",
                "common_scams": ["Overpriced bars in entertainment districts"],
                "emergency_number": "110 (Police), 119 (Fire/Medical)"
            }
        }
    }
    
    return location_context

def answer_contextual_question(question: str, trip_id: Optional[str] = None) -> Dict[str, Any]:
    """Answer user questions with full context awareness using Claude AI."""
    
    # Get user context
    user_context = get_user_context()
    location_context = get_location_context()
    
    # Get trip context if provided
    trip_context = None
    if trip_id:
        trip_context = get_trip_context(trip_id)
    
    # Get enhanced context from Gmail and LimitlessAI
    gmail_data = get_gmail_data(limit=10, date_range="7d")
    limitless_data = get_limitless_data(limit=10, date_range="7d") 
    travel_events = extract_travel_events(trip_id)
    
    # Build comprehensive context for AI
    full_context = {
        "user": user_context,
        "location": location_context,
        "trip": trip_context,
        "recent_gmail_activity": gmail_data.get("data", [])[:3],  # Recent 3 emails
        "recent_conversations": limitless_data.get("data", [])[:3],  # Recent 3 conversations
        "spending_summary": travel_events.get("spending_summary", {}),
        "question": question,
        "timestamp": datetime.now().isoformat()
    }
    
    try:
        # Try to use OpenAI GPT API if available
        openai_response = _get_openai_response(question, full_context)
        
        return {
            "context_assembled": full_context,
            "ready_for_ai": True,
            "question": question,
            "ai_response": openai_response,
            "ai_used": True,
            "ai_provider": "openai"
        }
        
    except Exception as e:
        # Fallback to enhanced mock response
        mock_response = _generate_enhanced_mock_response(question, full_context)
        
        return {
            "context_assembled": full_context,
            "ready_for_ai": True,
            "question": question,
            "ai_response": mock_response,
            "ai_used": False,
            "fallback_reason": str(e)
        }

def get_preferences() -> str:
    """Get global user preferences - legacy function."""
    user_context = get_user_context()
    
    prefs = []
    prefs.append("# Global User Preferences")
    prefs.append(f"- Name: {user_context['profile']['name']}")
    prefs.append("- Food preferences: " + ", ".join(user_context['profile']['preferences']['food']))
    prefs.append("- Activity interests: " + ", ".join(user_context['profile']['preferences']['activities']))
    prefs.append(f"- Budget style: {user_context['profile']['preferences']['budget_style']}")
    prefs.append(f"- Travel style: {user_context['profile']['preferences']['travel_style']}")
    
    return "\n".join(prefs)

def get_gmail_data(query: str = "", limit: int = 10, date_range: Optional[str] = None) -> Dict[str, Any]:
    """Get Gmail data from Universal Memory structure"""
    
    try:
        gmail_data = []
        
        if not os.path.exists(GMAIL_DATA_DIR):
            return {
                "success": True,
                "data": [],
                "message": "Gmail data directory not found in Universal Memory",
                "total_found": 0
            }
        
        # Search through Gmail markdown files
        gmail_files = []
        for root, dirs, files in os.walk(GMAIL_DATA_DIR):
            for file in files:
                if file.endswith('.md'):
                    gmail_files.append(os.path.join(root, file))
        
        # Filter by date range if specified
        if date_range:
            cutoff_date = _get_cutoff_date(date_range)
        else:
            cutoff_date = None
        
        for gmail_file in gmail_files[:limit]:
            try:
                # Get file metadata
                file_stats = os.stat(gmail_file)
                file_date = datetime.fromtimestamp(file_stats.st_mtime)
                
                # Skip if outside date range
                if cutoff_date and file_date < cutoff_date:
                    continue
                
                # Read content
                with open(gmail_file, 'r', encoding='utf-8') as f:
                    content = f.read()
                
                # Filter by query if specified
                if query and query.lower() not in content.lower():
                    continue
                
                # Extract spending information from Gmail content
                spending_info = _extract_spending_from_email(content)
                
                gmail_item = {
                    "file_path": gmail_file,
                    "filename": os.path.basename(gmail_file),
                    "date": file_date.isoformat(),
                    "content_preview": content[:500] + "..." if len(content) > 500 else content,
                    "content_length": len(content),
                    "contains_receipts": any(word in content.lower() for word in ["receipt", "購入", "payment", "invoice", "領収", "charged", "paid"]),
                    "spending_detected": spending_info
                }
                
                gmail_data.append(gmail_item)
                
            except Exception as e:
                continue
        
        return {
            "success": True,
            "data": gmail_data[:limit],
            "query_used": query,
            "total_found": len(gmail_data),
            "date_range": date_range,
            "source": "gmail"
        }
        
    except Exception as e:
        return {
            "success": False,
            "error": f"Failed to get Gmail data: {e}",
            "data": []
        }

def get_limitless_data(query: str = "", limit: int = 10, date_range: Optional[str] = None) -> Dict[str, Any]:
    """Get LimitlessAI conversation data from Universal Memory structure"""
    
    try:
        limitless_data = []
        
        if not os.path.exists(LIMITLESS_DATA_DIR):
            return {
                "success": True,
                "data": [],
                "message": "LimitlessAI data directory not found in Universal Memory",
                "total_found": 0
            }
        
        # Search through LimitlessAI files
        limitless_files = []
        for root, dirs, files in os.walk(LIMITLESS_DATA_DIR):
            for file in files:
                if file.endswith(('.md', '.txt', '.yaml', '.json')):
                    limitless_files.append(os.path.join(root, file))
        
        # Filter by date range if specified
        if date_range:
            cutoff_date = _get_cutoff_date(date_range)
        else:
            cutoff_date = None
        
        for limitless_file in limitless_files[:limit]:
            try:
                # Get file metadata
                file_stats = os.stat(limitless_file)
                file_date = datetime.fromtimestamp(file_stats.st_mtime)
                
                # Skip if outside date range
                if cutoff_date and file_date < cutoff_date:
                    continue
                
                # Read content
                with open(limitless_file, 'r', encoding='utf-8') as f:
                    content = f.read()
                
                # Filter by query if specified
                if query and query.lower() not in content.lower():
                    continue
                
                # Extract spending and personal context from LimitlessAI content
                spending_info = _extract_spending_from_conversation(content)
                personal_context = _extract_personal_context_from_limitless(content)
                
                limitless_item = {
                    "file_path": limitless_file,
                    "filename": os.path.basename(limitless_file),
                    "date": file_date.isoformat(),
                    "content_preview": content[:500] + "..." if len(content) > 500 else content,
                    "content_length": len(content),
                    "contains_spending": any(word in content for word in ["¥", "$", "円", "paid", "買った", "purchase"]),
                    "contains_travel": any(word in content.lower() for word in ["travel", "trip", "flight", "hotel", "旅行", "出張"]),
                    "spending_detected": spending_info,
                    "personal_context": personal_context
                }
                
                limitless_data.append(limitless_item)
                
            except Exception as e:
                continue
        
        return {
            "success": True,
            "data": limitless_data[:limit],
            "query_used": query,
            "total_found": len(limitless_data),
            "date_range": date_range,
            "source": "limitless"
        }
        
    except Exception as e:
        return {
            "success": False,
            "error": f"Failed to get LimitlessAI data: {e}",
            "data": []
        }

def extract_travel_events(trip_id: Optional[str] = None, event_types: List[str] = None) -> Dict[str, Any]:
    """Extract travel-related events from Gmail and LimitlessAI data"""
    
    if event_types is None:
        event_types = ["bookings", "transactions", "activities"]
    
    try:
        travel_events = []
        total_spending = 0.0
        spending_breakdown = {"gmail": 0.0, "limitless": 0.0}
        
        # Get Gmail data
        gmail_result = get_gmail_data(query="", limit=50)
        
        # Get LimitlessAI data  
        limitless_result = get_limitless_data(query="", limit=50)
        
        # Process Gmail data for travel events and spending
        if gmail_result.get("success"):
            for gmail_item in gmail_result.get("data", []):
                content = gmail_item.get("content_preview", "")
                
                # Extract events and spending
                events = _extract_events_from_text(content, gmail_item, "gmail")
                travel_events.extend(events)
                
                # Add spending from Gmail receipts
                spending = gmail_item.get("spending_detected", {})
                if spending.get("amount"):
                    spending_breakdown["gmail"] += spending.get("amount", 0)
                    total_spending += spending.get("amount", 0)
        
        # Process LimitlessAI data for travel events and spending
        if limitless_result.get("success"):
            for limitless_item in limitless_result.get("data", []):
                content = limitless_item.get("content_preview", "")
                
                # Extract events and spending
                events = _extract_events_from_text(content, limitless_item, "limitless")
                travel_events.extend(events)
                
                # Add spending from conversations
                spending = limitless_item.get("spending_detected", {})
                if spending.get("amount"):
                    spending_breakdown["limitless"] += spending.get("amount", 0)
                    total_spending += spending.get("amount", 0)
        
        # Filter by trip_id if specified
        if trip_id:
            travel_events = [e for e in travel_events if e.get("related_trip_id") == trip_id]
        
        # Filter by event types
        travel_events = [e for e in travel_events if e.get("event_type") in event_types]
        
        # Sort by date (newest first)
        travel_events.sort(key=lambda x: x.get("date", ""), reverse=True)
        
        return {
            "success": True,
            "events": travel_events[:20],
            "total_found": len(travel_events),
            "spending_summary": {
                "total_spending": total_spending,
                "currency": "JPY",
                "breakdown_by_source": spending_breakdown,
                "sources_with_spending": [k for k, v in spending_breakdown.items() if v > 0]
            },
            "trip_id_filter": trip_id,
            "event_types_filter": event_types,
            "sources_checked": ["gmail", "limitless"]
        }
        
    except Exception as e:
        return {
            "success": False,
            "error": f"Failed to extract travel events: {e}",
            "events": []
        }

def _extract_spending_from_email(email_content: str) -> Dict[str, Any]:
    """Extract spending information from Gmail email content with currency conversion"""
    import re
    
    spending_info = {"detected": False, "amount": 0, "currency": None, "merchant": None}
    
    # Enhanced currency patterns
    currency_patterns = [
        # Japanese Yen
        (r'¥([\d,]+)', "JPY"),
        (r'([\d,]+)円', "JPY"),
        (r'合計[：:\s]*([\d,]+)円', "JPY"),
        (r'total[：:\s]*¥([\d,]+)', "JPY"),
        (r'charged[：:\s]*¥([\d,]+)', "JPY"),
        # USD
        (r'\$([\d,]+\.?\d*)', "USD"),
        (r'total[：:\s]*\$([\d,]+\.?\d*)', "USD"),
        (r'charged[：:\s]*\$([\d,]+\.?\d*)', "USD"),
        # EUR
        (r'€([\d,]+\.?\d*)', "EUR"),
        (r'([\d,]+\.?\d*)\s*EUR', "EUR"),
        # GBP
        (r'£([\d,]+\.?\d*)', "GBP"),
        (r'([\d,]+\.?\d*)\s*GBP', "GBP"),
        # CNY
        (r'￥([\d,]+\.?\d*)', "CNY"),
        (r'([\d,]+\.?\d*)\s*CNY', "CNY"),
        # KRW
        (r'₩([\d,]+)', "KRW"),
        (r'([\d,]+)\s*KRW', "KRW")
    ]
    
    # Look for merchant/store names
    merchant_patterns = [
        r'from\s+([A-Za-z0-9\s&\-\.]+)',
        r'at\s+([A-Za-z0-9\s&\-\.]+)',
        r'店舗名[：:\s]*(.+)',
        r'merchant[：:\s]*(.+)',
        r'payee[：:\s]*(.+)',
        r'vendor[：:\s]*(.+)'
    ]
    
    # Check for currency amounts
    for pattern, currency in currency_patterns:
        match = re.search(pattern, email_content, re.IGNORECASE)
        if match:
            amount_str = match.group(1).replace(',', '')
            try:
                amount = float(amount_str)
                spending_info.update({
                    "detected": True,
                    "amount": amount,
                    "currency": currency
                })
                break
            except ValueError:
                continue
    
    # Extract merchant name
    for pattern in merchant_patterns:
        match = re.search(pattern, email_content, re.IGNORECASE)
        if match:
            merchant = match.group(1).strip()
            # Clean up merchant name
            merchant = re.sub(r'\s+', ' ', merchant)  # Remove extra spaces
            if len(merchant) > 3 and len(merchant) < 100:  # Reasonable length
                spending_info["merchant"] = merchant
                break
    
    # Add conversion to JPY if different currency detected
    if spending_info.get("detected") and spending_info.get("currency") != "JPY":
        try:
            conversion_result = convert_currency(
                spending_info["amount"], 
                spending_info["currency"], 
                "JPY"
            )
            if conversion_result.get("success"):
                spending_info["conversion_to_jpy"] = conversion_result
        except Exception:
            pass  # Conversion failed, but original amount is still valid
    
    return spending_info

def _extract_spending_from_conversation(conversation_content: str) -> Dict[str, Any]:
    """Extract spending information from LimitlessAI conversation content"""
    import re
    
    spending_info = {"detected": False, "amount": 0, "currency": None, "context": None}
    
    # Conversation spending patterns (more casual)
    spending_patterns = [
        r'([\d,]+)円で',
        r'([\d,]+)円かかった',
        r'¥([\d,]+)で',
        r'¥([\d,]+)使った',
        r'bought.*for\s*¥([\d,]+)',
        r'paid\s*¥([\d,]+)',
        r'spent\s*¥([\d,]+)'
    ]
    
    # Context patterns
    context_patterns = [
        r'([\d,]+)円で(.{10,50})',
        r'¥([\d,]+)で(.{10,50})',
        r'bought\s+(.{5,30})\s+for',
        r'paid.*for\s+(.{5,30})'
    ]
    
    # Look for spending amounts
    for pattern in spending_patterns:
        match = re.search(pattern, conversation_content, re.IGNORECASE)
        if match:
            amount_str = match.group(1).replace(',', '')
            try:
                amount = float(amount_str)
                spending_info.update({
                    "detected": True,
                    "amount": amount,
                    "currency": "JPY"
                })
                break
            except ValueError:
                continue
    
    # Extract context if spending detected
    if spending_info["detected"]:
        for pattern in context_patterns:
            match = re.search(pattern, conversation_content, re.IGNORECASE)
            if match:
                if len(match.groups()) >= 2:
                    context = match.group(2).strip()
                    spending_info["context"] = context
                break
    
    return spending_info

def _extract_personal_context_from_limitless(conversation_content: str) -> Dict[str, Any]:
    """Extract personal context and preferences from LimitlessAI conversations"""
    
    personal_context = {
        "food_mentions": [],
        "activity_mentions": [],
        "preference_indicators": [],
        "mood_indicators": []
    }
    
    # Food-related mentions
    food_keywords = ["coffee", "コーヒー", "lunch", "昼食", "dinner", "夕食", "restaurant", "レストラン", "sushi", "寿司", "ramen", "ラーメン"]
    
    # Activity mentions
    activity_keywords = ["museum", "美術館", "shopping", "買い物", "walking", "散歩", "meeting", "会議", "work", "仕事"]
    
    # Preference indicators
    preference_keywords = ["like", "好き", "love", "愛", "prefer", "選ぶ", "favorite", "お気に入り"]
    
    # Mood indicators  
    mood_keywords = ["tired", "疲れた", "excited", "楽しい", "happy", "嬉しい", "stressed", "ストレス"]
    
    content_lower = conversation_content.lower()
    
    # Extract mentions
    for keyword in food_keywords:
        if keyword.lower() in content_lower:
            personal_context["food_mentions"].append(keyword)
    
    for keyword in activity_keywords:
        if keyword.lower() in content_lower:
            personal_context["activity_mentions"].append(keyword)
    
    for keyword in preference_keywords:
        if keyword.lower() in content_lower:
            personal_context["preference_indicators"].append(keyword)
    
    for keyword in mood_keywords:
        if keyword.lower() in content_lower:
            personal_context["mood_indicators"].append(keyword)
    
    return personal_context

def _get_cutoff_date(date_range: str) -> datetime:
    """Helper to parse date range strings like '7d', '30d'"""
    from datetime import timedelta
    
    if date_range.endswith('d'):
        days = int(date_range[:-1])
        return datetime.now() - timedelta(days=days)
    elif date_range.endswith('w'):
        weeks = int(date_range[:-1])
        return datetime.now() - timedelta(weeks=weeks)
    elif date_range.endswith('m'):
        months = int(date_range[:-1])
        return datetime.now() - timedelta(days=months*30)
    else:
        return datetime.now() - timedelta(days=30)  # Default 30 days

def _extract_events_from_text(content: str, source_item: Dict, source_type: str) -> List[Dict[str, Any]]:
    """Extract travel events from text content"""
    
    events = []
    
    # Booking patterns
    booking_patterns = [
        "booking confirmation", "予約確認", "reservation", "チケット",
        "flight", "hotel", "airbnb", "booking.com", "agoda"
    ]
    
    # Transaction patterns
    transaction_patterns = [
        "¥", "$", "円", "paid", "purchase", "bought", "買った", "支払い"
    ]
    
    # Activity patterns
    activity_patterns = [
        "restaurant", "レストラン", "museum", "美術館", "activity", "tour", "観光"
    ]
    
    # Check for bookings
    if any(pattern in content.lower() for pattern in booking_patterns):
        events.append({
            "event_type": "bookings",
            "source": source_type,
            "source_file": source_item.get("filename"),
            "date": source_item.get("date"),
            "content_preview": content[:200],
            "confidence": "medium",
            "spending_detected": source_item.get("spending_detected", {})
        })
    
    # Check for transactions
    if any(pattern in content for pattern in transaction_patterns):
        events.append({
            "event_type": "transactions", 
            "source": source_type,
            "source_file": source_item.get("filename"),
            "date": source_item.get("date"),
            "content_preview": content[:200],
            "confidence": "high",
            "spending_detected": source_item.get("spending_detected", {})
        })
    
    # Check for activities
    if any(pattern in content.lower() for pattern in activity_patterns):
        events.append({
            "event_type": "activities",
            "source": source_type, 
            "source_file": source_item.get("filename"),
            "date": source_item.get("date"),
            "content_preview": content[:200],
            "confidence": "medium",
            "spending_detected": source_item.get("spending_detected", {})
        })
    
    return events

def _get_openai_response(question: str, context: Dict[str, Any]) -> str:
    """Get AI response using OpenAI GPT API"""
    
    try:
        # Check if openai package is available
        try:
            from openai import OpenAI
        except ImportError:
            raise Exception("OpenAI package not installed. Install with: pip install openai")
        
        # Get OpenAI API key
        api_key = os.getenv('OPENAI_API_KEY')
        if not api_key:
            raise Exception("OPENAI_API_KEY environment variable not set")
        
        # Initialize OpenAI client
        client = OpenAI(api_key=api_key)
        
        # Build comprehensive context prompt
        system_prompt = """あなたは Universal Memory Travel Companion の AI アシスタントです。
ユーザーの個人的なコンテキスト（好み、旅行履歴、支出状況、現在地情報）を理解して、
質問に対して具体的で実用的な回答を提供してください。

主な機能：
- 現地の価格情報と比較した支出アドバイス
- 個人の好みに基づいた提案
- 旅行予算の状況を考慮した判断
- 現地の文化・安全情報の提供

回答は日本語で、簡潔で実用的にしてください。"""

        # Build user prompt with context
        user_prompt = f"""
ユーザーの質問: {question}

## ユーザーコンテキスト
名前: {context.get('user', {}).get('profile', {}).get('name', 'ユーザー')}
食事の好み: {', '.join(context.get('user', {}).get('profile', {}).get('preferences', {}).get('food', []))}
活動の好み: {', '.join(context.get('user', {}).get('profile', {}).get('preferences', {}).get('activities', []))}
旅行スタイル: {context.get('user', {}).get('profile', {}).get('preferences', {}).get('travel_style', '不明')}

## 現在地情報
都市: {context.get('location', {}).get('current_location', {}).get('city', '不明')}
現地時刻: {context.get('location', {}).get('current_location', {}).get('local_time', '不明')}
タクシー料金: {context.get('location', {}).get('travel_context', {}).get('transport', {}).get('typical_taxi_rate', '情報なし')}
コーヒー価格: {context.get('location', {}).get('travel_context', {}).get('transport', {}).get('typical_coffee_price', '情報なし')}
ランチ価格: {context.get('location', {}).get('travel_context', {}).get('transport', {}).get('typical_lunch_price', '情報なし')}
"""
        
        # Add trip context if available
        if context.get('trip'):
            trip = context['trip'].get('trip_data', {})
            user_prompt += f"""
## 旅行情報
旅行: {trip.get('title', '現在の旅行')}
目的地: {trip.get('destination', {}).get('city', '不明')}
予算: {trip.get('budget', {}).get('total', 0):,} {trip.get('budget', {}).get('currency', 'JPY')}
"""
        
        # Add spending context if available
        spending_summary = context.get('spending_summary', {})
        if spending_summary.get('total_spending', 0) > 0:
            user_prompt += f"""
## 最近の支出状況
総支出: {spending_summary.get('total_spending', 0):,} {spending_summary.get('currency', 'JPY')}
支出源: {', '.join(spending_summary.get('sources_with_spending', []))}
"""
        
        # Add recent activity context
        recent_gmail = context.get('recent_gmail_activity', [])
        if recent_gmail:
            user_prompt += f"\n## 最近のメール活動\n"
            for email in recent_gmail:
                if email.get('spending_detected', {}).get('detected'):
                    spending = email['spending_detected']
                    user_prompt += f"- {spending.get('merchant', '不明店舗')}: {spending.get('amount', 0)} {spending.get('currency', '')}\n"
        
        recent_conversations = context.get('recent_conversations', [])
        if recent_conversations:
            user_prompt += f"\n## 最近の会話履歴\n"
            for conv in recent_conversations:
                personal_ctx = conv.get('personal_context', {})
                if personal_ctx.get('food_mentions'):
                    user_prompt += f"- 食べ物への言及: {', '.join(personal_ctx['food_mentions'][:3])}\n"
        
        user_prompt += f"""
この情報を踏まえて、ユーザーの質問「{question}」に対して、
具体的で実用的な回答をお願いします。"""
        
        # Make API call to OpenAI
        response = client.chat.completions.create(
            model="gpt-4o-mini",  # Use GPT-4o-mini for cost efficiency
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt}
            ],
            max_tokens=500,
            temperature=0.7
        )
        
        return response.choices[0].message.content
        
    except Exception as e:
        raise Exception(f"OpenAI API error: {e}")

def _generate_enhanced_mock_response(question: str, context: Dict[str, Any]) -> str:
    """Generate enhanced mock response using context data"""
    
    user_name = context.get("user", {}).get("profile", {}).get("name", "ユーザー")
    location = context.get("location", {}).get("current_location", {}).get("city", "現在地")
    
    # Enhanced pattern matching with spending context
    spending_summary = context.get("spending_summary", {})
    total_spending = spending_summary.get("total_spending", 0)
    currency = spending_summary.get("currency", "JPY")
    
    # Taxi/price related questions
    if any(word in question for word in ["ぼったくり", "タクシー", "高い", "料金"]):
        taxi_rate = context.get("location", {}).get("travel_context", {}).get("transport", {}).get("typical_taxi_rate", "320円基本料金プラス280メートルごとに80円")
        
        response = f"{location}のタクシー標準料金は{taxi_rate}です。メーターが動いているか確認してみてください。"
        
        if total_spending > 0:
            response += f"\n\nちなみに、最近の支出状況を見ると{total_spending:,}{currency}使っていますね。"
        
        return response
    
    # Food related questions  
    elif any(word in question for word in ["お腹", "空いた", "食べ", "レストラン", "飯"]):
        food_prefs = context.get("user", {}).get("profile", {}).get("preferences", {}).get("food", ["地元料理"])
        lunch_price = context.get("location", {}).get("travel_context", {}).get("transport", {}).get("typical_lunch_price", "800円から1200円")
        
        response = f"お疲れ様です！{location}で{food_prefs[0]}がお好みでしたね。ランチの相場は{lunch_price}ぐらいです。"
        
        # Add recent food mentions from conversations
        recent_conversations = context.get("recent_conversations", [])
        food_mentions = []
        for conv in recent_conversations:
            personal_ctx = conv.get("personal_context", {})
            food_mentions.extend(personal_ctx.get("food_mentions", []))
        
        if food_mentions:
            unique_foods = list(set(food_mentions[:3]))
            response += f"\n最近{', '.join(unique_foods)}についてお話していましたね。"
        
        return response
    
    # Coffee related questions
    elif any(word in question for word in ["コーヒー", "カフェ", "喫茶"]):
        coffee_price = context.get("location", {}).get("travel_context", {}).get("transport", {}).get("typical_coffee_price", "300円から500円")
        
        response = f"{location}のコーヒーの相場は{coffee_price}です。"
        
        # Check recent spending on coffee
        recent_gmail = context.get("recent_gmail_activity", [])
        coffee_spendings = []
        for email in recent_gmail:
            spending = email.get("spending_detected", {})
            if spending.get("detected") and spending.get("merchant"):
                merchant = spending["merchant"].lower()
                if any(word in merchant for word in ["coffee", "starbucks", "cafe", "コーヒー"]):
                    coffee_spendings.append(spending)
        
        if coffee_spendings:
            recent = coffee_spendings[0]
            response += f"\n最近{recent.get('merchant')}で{recent.get('amount')}{recent.get('currency')}使っていますね。"
        
        return response
    
    # Budget related questions
    elif any(word in question for word in ["予算", "お金", "支出", "残り"]):
        trip = context.get("trip", {})
        if trip and trip.get("trip_data"):
            budget = trip["trip_data"].get("budget", {}).get("total", 0)
            currency_trip = trip["trip_data"].get("budget", {}).get("currency", "円")
            
            response = f"現在の旅行予算は{budget:,}{currency_trip}ですね。"
            
            if total_spending > 0:
                remaining = budget - total_spending if budget > 0 else 0
                response += f"\n支出状況: {total_spending:,}{currency}使用、残り約{remaining:,}{currency_trip}です。"
        else:
            if total_spending > 0:
                response = f"最近の支出は{total_spending:,}{currency}ですね。詳細な予算情報を設定しますか？"
            else:
                response = "予算情報を確認しています。どの旅行の予算についてお知りになりたいですか？"
        
        return response
    
    # Generic travel questions
    else:
        response = f"{user_name}さん、{location}での「{question}」についてお答えします。"
        
        if total_spending > 0:
            response += f"\n現在地の情報と、最近の支出状況（{total_spending:,}{currency}）を確認して、最適なアドバイスをお伝えしますね。"
        else:
            response += "\n現在地の情報を確認して、最適なアドバイスをお伝えしますね。"
        
        response += "\n他に何かご質問はありますか？"
        
        return response

def get_exchange_rates(base_currency: str = "JPY") -> Dict[str, Any]:
    """Get current exchange rates from API"""
    
    try:
        # Using free exchange rate API
        response = requests.get(f"https://api.exchangerate-api.com/v4/latest/{base_currency}", timeout=10)
        
        if response.status_code == 200:
            data = response.json()
            return {
                "success": True,
                "base_currency": base_currency,
                "rates": data.get("rates", {}),
                "last_updated": data.get("date", datetime.now().strftime("%Y-%m-%d")),
                "provider": "exchangerate-api.com"
            }
        else:
            raise Exception(f"API returned status code {response.status_code}")
            
    except Exception as e:
        # Fallback to approximate rates if API fails
        return {
            "success": False,
            "error": str(e),
            "base_currency": base_currency,
            "fallback_rates": {
                "USD": 0.0067 if base_currency == "JPY" else 149.0,  # Approximate JPY/USD rate
                "EUR": 0.0061 if base_currency == "JPY" else 163.0,  # Approximate JPY/EUR rate
                "GBP": 0.0053 if base_currency == "JPY" else 188.0,  # Approximate JPY/GBP rate
                "CNY": 0.048 if base_currency == "JPY" else 21.0,    # Approximate JPY/CNY rate
                "KRW": 8.9 if base_currency == "JPY" else 0.11,     # Approximate JPY/KRW rate
            },
            "last_updated": datetime.now().strftime("%Y-%m-%d"),
            "provider": "fallback"
        }

def convert_currency(amount: float, from_currency: str, to_currency: str = "JPY") -> Dict[str, Any]:
    """Convert amount from one currency to another"""
    
    if from_currency == to_currency:
        return {
            "success": True,
            "original_amount": amount,
            "original_currency": from_currency,
            "converted_amount": amount,
            "converted_currency": to_currency,
            "exchange_rate": 1.0,
            "rate_date": datetime.now().strftime("%Y-%m-%d")
        }
    
    # Get exchange rates
    rates_data = get_exchange_rates(from_currency)
    
    if rates_data.get("success"):
        rates = rates_data.get("rates", {})
        if to_currency in rates:
            exchange_rate = rates[to_currency]
            converted_amount = amount * exchange_rate
            
            return {
                "success": True,
                "original_amount": amount,
                "original_currency": from_currency,
                "converted_amount": round(converted_amount, 2),
                "converted_currency": to_currency,
                "exchange_rate": exchange_rate,
                "rate_date": rates_data.get("last_updated"),
                "provider": rates_data.get("provider")
            }
    
    # Use fallback rates
    fallback_rates = rates_data.get("fallback_rates", {})
    if to_currency in fallback_rates:
        exchange_rate = fallback_rates[to_currency]
        converted_amount = amount * exchange_rate
        
        return {
            "success": True,
            "original_amount": amount,
            "original_currency": from_currency,
            "converted_amount": round(converted_amount, 2),
            "converted_currency": to_currency,
            "exchange_rate": exchange_rate,
            "rate_date": rates_data.get("last_updated"),
            "provider": "fallback",
            "warning": "Using approximate exchange rate"
        }
    
    return {
        "success": False,
        "error": f"Cannot convert from {from_currency} to {to_currency}",
        "original_amount": amount,
        "original_currency": from_currency
    }

def get_spending_with_currency_conversion(trip_id: Optional[str] = None, target_currency: str = "JPY") -> Dict[str, Any]:
    """Get spending summary with currency conversion to target currency"""
    
    try:
        # Get travel events with spending data
        events_result = extract_travel_events(trip_id)
        
        if not events_result.get("success"):
            return events_result
        
        events = events_result.get("events", [])
        spending_summary = events_result.get("spending_summary", {})
        
        # Get current exchange rates
        exchange_rates = get_exchange_rates(target_currency)
        
        # Process each event for currency conversion
        converted_events = []
        total_converted = 0.0
        currency_breakdown = {}
        
        for event in events:
            spending_info = event.get("spending_detected", {})
            
            if spending_info.get("detected") and spending_info.get("amount"):
                original_amount = spending_info["amount"]
                original_currency = spending_info.get("currency", "JPY")
                
                # Convert to target currency
                conversion_result = convert_currency(original_amount, original_currency, target_currency)
                
                # Add conversion info to event
                event["currency_conversion"] = conversion_result
                
                if conversion_result.get("success"):
                    converted_amount = conversion_result["converted_amount"]
                    total_converted += converted_amount
                    
                    # Track by original currency
                    if original_currency not in currency_breakdown:
                        currency_breakdown[original_currency] = {
                            "original_total": 0.0,
                            "converted_total": 0.0,
                            "exchange_rate": conversion_result.get("exchange_rate", 1.0),
                            "count": 0
                        }
                    
                    currency_breakdown[original_currency]["original_total"] += original_amount
                    currency_breakdown[original_currency]["converted_total"] += converted_amount
                    currency_breakdown[original_currency]["count"] += 1
            
            converted_events.append(event)
        
        return {
            "success": True,
            "events": converted_events,
            "total_found": len(converted_events),
            "currency_summary": {
                "target_currency": target_currency,
                "total_converted": round(total_converted, 2),
                "breakdown_by_original_currency": currency_breakdown,
                "exchange_rates_used": {
                    "provider": exchange_rates.get("provider"),
                    "last_updated": exchange_rates.get("last_updated"),
                    "rates_available": exchange_rates.get("success", False)
                }
            },
            "original_spending_summary": spending_summary,
            "trip_id_filter": trip_id
        }
        
    except Exception as e:
        return {
            "success": False,
            "error": f"Failed to get spending with currency conversion: {e}",
            "events": []
        }

# Enhanced Tools List
ENHANCED_TOOLS = [
    {
        "name": "um_list_trips",
        "description": "List all available trips with budget summaries",
        "input_schema": {
            "type": "object",
            "properties": {},
        },
        "handler": list_trips
    },
    {
        "name": "um_get_trip_context",
        "description": "Get comprehensive context (preferences, goals, travelers, etc.) for a trip",
        "input_schema": {
            "type": "object",
            "properties": {
                "trip_id": {"type": "string"}
            },
            "required": ["trip_id"]
        },
        "handler": get_trip_context
    },
    {
        "name": "um_get_trip_budget",
        "description": "Get real-time budget analysis with spending breakdown by category",
        "input_schema": {
            "type": "object",
            "properties": {
                "trip_id": {"type": "string"}
            },
            "required": ["trip_id"]
        },
        "handler": get_trip_budget
    },
    {
        "name": "um_get_trip_transactions",
        "description": "Get recent transactions for a trip",
        "input_schema": {
            "type": "object",
            "properties": {
                "trip_id": {"type": "string"},
                "limit": {"type": "integer", "default": 10}
            },
            "required": ["trip_id"]
        },
        "handler": get_trip_transactions
    },
    {
        "name": "um_get_user_context",
        "description": "Get comprehensive user profile, preferences, and travel history",
        "input_schema": {
            "type": "object",
            "properties": {},
        },
        "handler": get_user_context
    },
    {
        "name": "um_get_location_context", 
        "description": "Get current location info including local prices, culture, safety tips",
        "input_schema": {
            "type": "object",
            "properties": {
                "location": {"type": "string", "description": "Optional location override"}
            },
        },
        "handler": get_location_context
    },
    {
        "name": "um_answer_contextual_question",
        "description": "Answer any travel question with full user and location context (no context needed from user)",
        "input_schema": {
            "type": "object",
            "properties": {
                "question": {"type": "string"},
                "trip_id": {"type": "string", "description": "Optional trip context"}
            },
            "required": ["question"]
        },
        "handler": answer_contextual_question
    },
    {
        "name": "um_get_preferences",
        "description": "Get user preferences (legacy - use um_get_user_context for full profile)",
        "input_schema": {
            "type": "object",
            "properties": {},
        },
        "handler": get_preferences
    },
    {
        "name": "um_get_gmail_data",
        "description": "Get Gmail data from Universal Memory structure",
        "input_schema": {
            "type": "object",
            "properties": {
                "query": {"type": "string", "description": "Search query for Gmail data"},
                "limit": {"type": "number", "default": 10, "description": "Maximum number of results"},
                "date_range": {"type": "string", "description": "Date range filter (e.g., '7d', '30d')"}
            },
        },
        "handler": get_gmail_data
    },
    {
        "name": "um_get_limitless_data",
        "description": "Get LimitlessAI conversation data from Universal Memory structure",
        "input_schema": {
            "type": "object",
            "properties": {
                "query": {"type": "string", "description": "Search query for conversation data"},
                "limit": {"type": "number", "default": 10, "description": "Maximum number of results"},
                "date_range": {"type": "string", "description": "Date range filter (e.g., '7d', '30d')"}
            },
        },
        "handler": get_limitless_data
    },
    {
        "name": "um_extract_travel_events",
        "description": "Extract travel-related events from Gmail and LimitlessAI data",
        "input_schema": {
            "type": "object", 
            "properties": {
                "trip_id": {"type": "string", "description": "Optional trip context for filtering"},
                "event_types": {"type": "array", "items": {"type": "string"}, "description": "Event types to extract (bookings, transactions, activities)"}
            },
        },
        "handler": extract_travel_events
    },
    {
        "name": "um_get_exchange_rates",
        "description": "Get current exchange rates for currency conversion",
        "input_schema": {
            "type": "object",
            "properties": {
                "base_currency": {"type": "string", "default": "JPY", "description": "Base currency for rates (JPY, USD, EUR, etc.)"}
            },
        },
        "handler": get_exchange_rates
    },
    {
        "name": "um_convert_currency",
        "description": "Convert amount from one currency to another with current rates",
        "input_schema": {
            "type": "object",
            "properties": {
                "amount": {"type": "number", "description": "Amount to convert"},
                "from_currency": {"type": "string", "description": "Source currency code (USD, EUR, JPY, etc.)"},
                "to_currency": {"type": "string", "default": "JPY", "description": "Target currency code"}
            },
            "required": ["amount", "from_currency"]
        },
        "handler": convert_currency
    },
    {
        "name": "um_get_spending_with_conversion",
        "description": "Get spending summary with all amounts converted to target currency (default JPY)",
        "input_schema": {
            "type": "object",
            "properties": {
                "trip_id": {"type": "string", "description": "Optional trip context for filtering"},
                "target_currency": {"type": "string", "default": "JPY", "description": "Target currency for conversion"}
            },
        },
        "handler": get_spending_with_currency_conversion
    }
]

# For backward compatibility
TOOLS = ENHANCED_TOOLS