"""
Claude API integration for Universal Memory Travel Companion
Handles receipt processing, transaction extraction, and contextual AI responses
"""

import os
import json
import base64
from typing import Dict, Any, Optional, List
from datetime import datetime
import yaml

try:
    from anthropic import Anthropic
except ImportError:
    print("Warning: anthropic package not installed. Install with: pip install anthropic")
    Anthropic = None

class ClaudeClient:
    """Claude API client for travel companion AI features"""
    
    def __init__(self, api_key: Optional[str] = None):
        self.api_key = api_key or os.getenv('ANTHROPIC_API_KEY')
        if not self.api_key:
            raise ValueError("ANTHROPIC_API_KEY environment variable required")
        
        if Anthropic is None:
            raise ImportError("anthropic package required. Install with: pip install anthropic")
            
        self.client = Anthropic(api_key=self.api_key)
        
    def extract_transaction_from_text(self, text: str, context: Optional[Dict] = None) -> Dict[str, Any]:
        """Extract transaction data from text (email, transcript, etc.)"""
        
        system_prompt = """You are a financial transaction extraction specialist. 
Extract structured transaction data from text inputs like emails, receipts, or conversation transcripts.
Return only valid JSON with the following structure:

{
  "transactions": [
    {
      "merchant": "string",
      "amount": number,
      "currency": "string (ISO 4217 code)",
      "date": "ISO datetime string",
      "category": "accommodation|food|transport|activities|shopping|other",
      "subcategory": "string (optional)",
      "payment_method": "cash|credit_card|debit_card|digital_wallet|other",
      "location": {
        "name": "string (optional)",
        "country": "string (ISO 2-letter code, optional)"
      },
      "confidence": number (0.0-1.0),
      "notes": "string (optional)"
    }
  ],
  "extraction_confidence": number (0.0-1.0),
  "processing_notes": "string (optional)"
}

If no transactions found, return {"transactions": [], "extraction_confidence": 0.0}
"""

        user_prompt = f"""Extract transaction information from this text:

{text}"""

        if context:
            user_prompt += f"\n\nAdditional context: {json.dumps(context, indent=2)}"

        try:
            response = self.client.messages.create(
                model="claude-3-sonnet-20240229",
                max_tokens=1500,
                temperature=0.1,  # Low temperature for factual extraction
                system=system_prompt,
                messages=[
                    {"role": "user", "content": user_prompt}
                ]
            )
            
            # Parse JSON response
            result_text = response.content[0].text
            result = json.loads(result_text)
            
            # Add metadata
            result["extraction_metadata"] = {
                "model": "claude-3-sonnet-20240229",
                "timestamp": datetime.now().isoformat(),
                "input_length": len(text),
                "tokens_used": response.usage.input_tokens + response.usage.output_tokens
            }
            
            return result
            
        except json.JSONDecodeError as e:
            return {
                "transactions": [],
                "extraction_confidence": 0.0,
                "error": f"Failed to parse Claude response: {e}",
                "raw_response": result_text if 'result_text' in locals() else None
            }
        except Exception as e:
            return {
                "transactions": [],
                "extraction_confidence": 0.0,
                "error": f"Claude API error: {e}"
            }

    def extract_transaction_from_image(self, image_data: bytes, image_type: str = "image/jpeg") -> Dict[str, Any]:
        """Extract transaction data from receipt image"""
        
        system_prompt = """You are a receipt OCR and transaction extraction expert.
Analyze the receipt image and extract structured transaction data.
Return only valid JSON with the same structure as text extraction."""

        # Encode image to base64
        image_base64 = base64.b64encode(image_data).decode('utf-8')
        
        try:
            response = self.client.messages.create(
                model="claude-3-sonnet-20240229",
                max_tokens=1500,
                temperature=0.1,
                system=system_prompt,
                messages=[
                    {
                        "role": "user",
                        "content": [
                            {
                                "type": "text",
                                "text": "Extract transaction data from this receipt image:"
                            },
                            {
                                "type": "image",
                                "source": {
                                    "type": "base64",
                                    "media_type": image_type,
                                    "data": image_base64
                                }
                            }
                        ]
                    }
                ]
            )
            
            result_text = response.content[0].text
            result = json.loads(result_text)
            
            result["extraction_metadata"] = {
                "model": "claude-3-sonnet-20240229",
                "timestamp": datetime.now().isoformat(),
                "image_size_bytes": len(image_data),
                "tokens_used": response.usage.input_tokens + response.usage.output_tokens,
                "extraction_type": "image"
            }
            
            return result
            
        except json.JSONDecodeError as e:
            return {
                "transactions": [],
                "extraction_confidence": 0.0,
                "error": f"Failed to parse Claude response: {e}",
                "raw_response": result_text if 'result_text' in locals() else None
            }
        except Exception as e:
            return {
                "transactions": [],
                "extraction_confidence": 0.0,
                "error": f"Claude API error: {e}"
            }

    def analyze_spending_patterns(self, trip_data: Dict, transactions: List[Dict]) -> Dict[str, Any]:
        """Analyze spending patterns and provide insights"""
        
        system_prompt = """You are a travel budget analysis expert.
Analyze the spending data and provide insights, recommendations, and observations.
Consider the user's trip context, budget, and spending patterns.
Return structured JSON with insights and recommendations."""

        user_prompt = f"""Analyze this travel spending data:

Trip Information:
{json.dumps(trip_data, indent=2)}

Transactions:
{json.dumps(transactions, indent=2)}

Provide analysis including:
1. Spending pattern insights
2. Budget performance
3. Specific recommendations
4. Alerts or warnings
5. Comparison to typical travel spending"""

        try:
            response = self.client.messages.create(
                model="claude-3-sonnet-20240229", 
                max_tokens=2000,
                temperature=0.3,  # Slightly higher for creative insights
                system=system_prompt,
                messages=[
                    {"role": "user", "content": user_prompt}
                ]
            )
            
            result_text = response.content[0].text
            result = json.loads(result_text)
            
            result["analysis_metadata"] = {
                "model": "claude-3-sonnet-20240229",
                "timestamp": datetime.now().isoformat(),
                "transactions_analyzed": len(transactions),
                "tokens_used": response.usage.input_tokens + response.usage.output_tokens
            }
            
            return result
            
        except json.JSONDecodeError:
            # If JSON parsing fails, return structured format with text content
            return {
                "insights": [{"type": "general", "message": result_text}],
                "recommendations": [],
                "analysis_metadata": {
                    "model": "claude-3-sonnet-20240229",
                    "timestamp": datetime.now().isoformat(),
                    "format": "text_fallback"
                }
            }
        except Exception as e:
            return {
                "insights": [],
                "recommendations": [],
                "error": f"Analysis failed: {e}"
            }

    def answer_contextual_question(
        self, 
        question: str, 
        user_context: Dict, 
        location_context: Dict, 
        trip_context: Optional[Dict] = None
    ) -> str:
        """Answer user question with full context awareness"""
        
        system_prompt = """You are a knowledgeable travel companion AI assistant.
You have access to the user's profile, preferences, current location context, and trip information.
Answer questions directly and helpfully without asking for additional context.
Be concise but informative. Use the provided context to give personalized, location-aware responses.

For questions about prices, safety, culture, or local information, use your location context.
For questions about budget or spending, use the trip and transaction data.
For questions about preferences or recommendations, use the user's profile and travel history."""

        context_summary = f"""User Context:
{json.dumps(user_context, indent=2)}

Location Context:
{json.dumps(location_context, indent=2)}"""

        if trip_context:
            context_summary += f"""

Current Trip Context:
{json.dumps(trip_context, indent=2)}"""

        user_prompt = f"""{context_summary}

User Question: {question}

Provide a helpful, contextual answer:"""

        try:
            response = self.client.messages.create(
                model="claude-3-sonnet-20240229",
                max_tokens=1500,
                temperature=0.7,  # Higher temperature for conversational responses
                system=system_prompt,
                messages=[
                    {"role": "user", "content": user_prompt}
                ]
            )
            
            return response.content[0].text
            
        except Exception as e:
            return f"Sorry, I encountered an error processing your question: {e}"

    def categorize_transaction(
        self, 
        transaction_data: Dict, 
        context: Optional[Dict] = None
    ) -> Dict[str, Any]:
        """Intelligently categorize a transaction with confidence score"""
        
        system_prompt = """You are a transaction categorization expert.
Categorize the transaction into the most appropriate category and subcategory.
Consider the merchant name, amount, location, and any additional context.

Return JSON:
{
  "category": "accommodation|food|transport|activities|shopping|other",
  "subcategory": "string (specific type)",
  "confidence": number (0.0-1.0),
  "reasoning": "string (brief explanation)",
  "alternative_suggestions": [
    {"category": "string", "subcategory": "string", "confidence": number}
  ]
}"""

        prompt = f"""Transaction to categorize:
{json.dumps(transaction_data, indent=2)}"""

        if context:
            prompt += f"\n\nAdditional context:\n{json.dumps(context, indent=2)}"

        try:
            response = self.client.messages.create(
                model="claude-3-haiku-20240307",  # Faster model for categorization
                max_tokens=300,
                temperature=0.2,
                system=system_prompt,
                messages=[
                    {"role": "user", "content": prompt}
                ]
            )
            
            result = json.loads(response.content[0].text)
            return result
            
        except json.JSONDecodeError:
            # Fallback categorization
            merchant = transaction_data.get("merchant", "").lower()
            
            if any(word in merchant for word in ["hotel", "inn", "resort", "accommodation"]):
                category = "accommodation"
            elif any(word in merchant for word in ["restaurant", "cafe", "food", "coffee"]):
                category = "food"  
            elif any(word in merchant for word in ["taxi", "uber", "train", "flight", "transport"]):
                category = "transport"
            elif any(word in merchant for word in ["museum", "tour", "ticket", "attraction"]):
                category = "activities"
            else:
                category = "other"
                
            return {
                "category": category,
                "subcategory": "unknown",
                "confidence": 0.5,
                "reasoning": "Fallback categorization based on merchant keywords",
                "alternative_suggestions": []
            }
        except Exception as e:
            return {
                "category": "other",
                "subcategory": "unknown", 
                "confidence": 0.1,
                "reasoning": f"Categorization failed: {e}",
                "alternative_suggestions": []
            }