# AI Interaction Model - Universal Memory Travel Companion

## Overview

The AI Interaction Model defines how Claude integrates throughout the Universal Memory Travel Companion system to provide intelligent budget analysis, receipt processing, and conversational assistance.

## Architecture

### AI Integration Points

```
Frontend (Next.js)
├── Chat Interface
│   ├── Natural Language Queries
│   ├── Budget Conversations  
│   └── Travel Recommendations
├── Receipt Upload
│   ├── Image Processing
│   ├── OCR Extraction
│   └── Auto-categorization
└── Smart Insights
    ├── Spending Analysis
    ├── Budget Alerts
    └── Recommendations

Backend (MCP Server)
├── Claude API Client
│   ├── Receipt OCR Engine
│   ├── Budget Analyzer
│   └── Conversation Handler
├── AI Tool Endpoints
│   ├── Transaction Extraction
│   ├── Pattern Analysis
│   └── Recommendation Engine
└── Context Management
    ├── Trip Context
    ├── User Preferences
    └── Historical Data
```

## Core AI Capabilities

### 1. Receipt Processing & OCR

**Capability**: Extract structured transaction data from receipt images

**Implementation**:
```python
class ReceiptProcessor:
    def __init__(self, anthropic_client):
        self.client = anthropic_client
        
    async def extract_transaction(
        self, 
        image_data: bytes, 
        trip_context: Optional[TripContext] = None
    ) -> ExtractedTransaction:
        """Extract transaction details from receipt image"""
        
        system_prompt = """You are a financial transaction extraction specialist. 
        Extract structured data from receipt images for travel expense tracking."""
        
        user_prompt = self._build_extraction_prompt(trip_context)
        
        response = await self.client.messages.create(
            model="claude-3-sonnet-20240229",
            max_tokens=1500,
            system=system_prompt,
            messages=[{
                "role": "user",
                "content": [
                    {"type": "text", "text": user_prompt},
                    {"type": "image", "source": {
                        "type": "base64",
                        "media_type": "image/jpeg",
                        "data": base64.b64encode(image_data).decode()
                    }}
                ]
            }]
        )
        
        return self._parse_extraction(response.content[0].text)
```

**Input**: Receipt image (JPG, PNG, PDF)
**Output**: Structured transaction data
```json
{
  "merchant": "Tokyo Station Bento",
  "amount": 1250.0,
  "currency": "JPY",
  "date": "2025-11-29T12:30:00Z",
  "category": "food",
  "subcategory": "lunch", 
  "location": {
    "name": "Tokyo Station",
    "coordinates": [35.6812, 139.7671]
  },
  "items": [
    {"name": "Beef Bento", "price": 850},
    {"name": "Green Tea", "price": 200},
    {"name": "Tax", "price": 200}
  ],
  "confidence": 0.95,
  "extracted_text": "...",
  "suggested_tags": ["lunch", "station", "convenient"]
}
```

### 2. Budget Analysis & Insights

**Capability**: Analyze spending patterns and provide intelligent insights

**Implementation**:
```python
class BudgetAnalyzer:
    async def analyze_spending_patterns(
        self, 
        trip_id: str, 
        analysis_type: str = "comprehensive"
    ) -> AnalysisResult:
        """Generate AI-powered budget analysis"""
        
        # Gather trip data
        trip_data = await self.data_service.get_trip_data(trip_id)
        transactions = await self.data_service.get_trip_transactions(trip_id)
        budget = await self.data_service.get_trip_budget(trip_id)
        
        # Build analysis context
        analysis_prompt = self._build_analysis_prompt(
            trip_data, transactions, budget, analysis_type
        )
        
        response = await self.client.messages.create(
            model="claude-3-sonnet-20240229",
            max_tokens=2000,
            system=self._get_analysis_system_prompt(),
            messages=[{"role": "user", "content": analysis_prompt}]
        )
        
        return self._parse_analysis_response(response.content[0].text)
```

**Analysis Types**:
1. **Daily Spending Analysis**: Day-by-day spending breakdown
2. **Category Performance**: Budget vs actual by category
3. **Location Insights**: Spending patterns by location  
4. **Comparative Analysis**: Compare with similar trips/users
5. **Predictive Analysis**: Forecast remaining trip expenses

**Sample Analysis Output**:
```json
{
  "summary": {
    "total_spent": 380000,
    "budget_remaining": 120000,
    "daily_average": 42222,
    "projected_total": 465000,
    "budget_status": "over_budget"
  },
  "insights": [
    {
      "type": "alert",
      "category": "food", 
      "message": "Food spending is 20% over budget. Consider local markets instead of restaurants.",
      "severity": "medium",
      "suggestion": "Try convenience store meals or cook at accommodation"
    },
    {
      "type": "opportunity",
      "category": "transport",
      "message": "Transport spending is 20% under budget. You could upgrade to premium options.",
      "suggestion": "Consider JR Pass upgrade or taxi for convenience"
    }
  ],
  "recommendations": [
    {
      "action": "budget_reallocation",
      "from_category": "shopping", 
      "to_category": "food",
      "amount": 30000,
      "reason": "Adjust based on actual spending patterns"
    }
  ],
  "predictions": {
    "remaining_days": 3,
    "projected_daily_spend": 40000,
    "confidence": 0.87
  }
}
```

### 3. Conversational Budget Assistant

**Capability**: Natural language interface for budget queries and management

**Chat Interface Features**:
- Budget status inquiries
- Expense categorization help
- Travel recommendations
- Spending goal adjustments

**Implementation**:
```python
class BudgetChatBot:
    def __init__(self, anthropic_client, mcp_client):
        self.client = anthropic_client
        self.mcp = mcp_client
        self.conversation_history = []
        
    async def handle_message(
        self, 
        user_message: str, 
        trip_id: Optional[str] = None,
        user_context: Optional[UserContext] = None
    ) -> ChatResponse:
        """Handle conversational budget queries"""
        
        # Build conversation context
        system_context = await self._build_system_context(trip_id, user_context)
        
        # Add MCP tool availability
        available_tools = self._get_available_mcp_tools()
        
        response = await self.client.messages.create(
            model="claude-3-sonnet-20240229",
            max_tokens=1500,
            system=system_context,
            tools=available_tools,
            messages=self.conversation_history + [
                {"role": "user", "content": user_message}
            ]
        )
        
        # Handle tool calls
        if response.stop_reason == "tool_use":
            tool_results = await self._execute_mcp_tools(response.content)
            return await self._continue_with_tool_results(tool_results)
            
        return self._format_chat_response(response)
```

**Sample Conversations**:

```
User: "How am I doing with my Tokyo trip budget?"
Assistant: *[Uses um_get_trip_budget tool]* 
"You're currently at 76% of your budget with 3 days remaining. You've spent ¥380,000 out of ¥500,000. 
Food is running over budget (¥120k spent vs ¥100k planned), but transport is under budget. 
At your current pace, you might exceed budget by about ¥65,000. Would you like suggestions for adjusting?"

User: "Yes, give me some suggestions"
Assistant: "Here are 3 options:
1. **Reallocate**: Move ¥30k from shopping to food budget
2. **Optimize food**: Try convenience stores for breakfast (save ¥2k/day) 
3. **Extend budget**: Add ¥65k to total budget
I can implement any of these changes for you. Which would you prefer?"

User: "I just bought lunch for ¥1,250 at Tokyo Station"
Assistant: *[Uses um_add_transaction tool]*
"Added your ¥1,250 lunch to the food category. This brings your daily food spending to ¥4,200 today, 
which is within your adjusted target of ¥5,000/day. Tokyo Station can be pricey - 
the convenience store across the street usually has similar meals for ¥800-900."
```

**Natural Language Capabilities**:
- Budget status queries ("How much have I spent on food?")
- Transaction recording ("I spent $50 on dinner at...")  
- Category questions ("What counts as activities vs entertainment?")
- Comparative analysis ("How does this compare to my last trip?")
- Predictive questions ("Will I go over budget?")

### 4. Smart Categorization

**Capability**: Automatically categorize transactions and suggest improvements

**Implementation**:
```python
class SmartCategorizer:
    def __init__(self, anthropic_client):
        self.client = anthropic_client
        
    async def categorize_transaction(
        self, 
        transaction_data: dict,
        trip_context: TripContext,
        user_preferences: UserPreferences
    ) -> CategorySuggestion:
        """Intelligently categorize transaction with confidence score"""
        
        categorization_prompt = f"""
        Categorize this travel transaction based on context:
        
        Transaction: {transaction_data}
        Trip: {trip_context.destination} ({trip_context.dates})
        User preferences: {user_preferences}
        
        Available categories: accommodation, food, transport, activities, shopping, other
        
        Consider:
        - Location and merchant type
        - Time of day and trip context
        - User's past categorization patterns
        - Cultural context of destination
        
        Return: category, subcategory, confidence (0-1), reasoning
        """
        
        response = await self.client.messages.create(
            model="claude-3-haiku-20240307",  # Fast model for categorization
            max_tokens=300,
            system="You are a travel expense categorization expert.",
            messages=[{"role": "user", "content": categorization_prompt}]
        )
        
        return self._parse_categorization_response(response.content[0].text)
```

**Categorization Logic**:
```json
{
  "merchant": "7-Eleven Tokyo Station",
  "amount": 850,
  "time": "07:30",
  "suggested_category": "food",
  "suggested_subcategory": "breakfast", 
  "confidence": 0.92,
  "reasoning": "Early morning purchase at convenience store, typical breakfast amount",
  "alternative_suggestions": [
    {"category": "other", "subcategory": "snacks", "confidence": 0.15}
  ]
}
```

### 5. Travel Recommendations Engine

**Capability**: Provide budget-aware travel suggestions

**Implementation**:
```python
class TravelRecommendationsEngine:
    async def get_budget_aware_recommendations(
        self,
        trip_id: str,
        budget_status: BudgetStatus,
        remaining_days: int
    ) -> List[Recommendation]:
        """Generate recommendations based on current budget status"""
        
        trip_data = await self.data_service.get_trip_data(trip_id)
        local_context = await self.external_apis.get_destination_context(trip_data.destination)
        
        recommendation_prompt = f"""
        Generate budget-aware travel recommendations:
        
        Trip: {trip_data.destination}
        Remaining days: {remaining_days}
        Budget status: {budget_status.status} ({budget_status.remaining_amount} remaining)
        Categories over budget: {budget_status.over_budget_categories}
        Categories under budget: {budget_status.under_budget_categories}
        
        Local context: {local_context}
        
        Provide 5 specific, actionable recommendations that:
        1. Help optimize remaining budget
        2. Suggest local alternatives for expensive categories
        3. Recommend free/cheap activities if over budget
        4. Suggest upgrade opportunities if under budget
        """
        
        response = await self.client.messages.create(
            model="claude-3-sonnet-20240229",
            max_tokens=1200,
            system="You are a budget-conscious travel advisor with deep local knowledge.",
            messages=[{"role": "user", "content": recommendation_prompt}]
        )
        
        return self._parse_recommendations_response(response.content[0].text)
```

**Recommendation Types**:
- **Money-saving tips**: "Try Tokyo's incredible konbini (convenience store) meals"
- **Budget reallocation**: "Skip expensive Ginza shopping, explore Harajuku street food instead"
- **Free activities**: "Visit Meiji Shrine (free) instead of Tokyo Skytree (¥2,100)"
- **Local insights**: "Lunch sets at local restaurants are 50% cheaper than dinner"
- **Upgrade suggestions**: "Your transport budget has room - consider a JR Pass upgrade"

## AI Context Management

### Trip Context Tracking
```python
class TripContextManager:
    def __init__(self):
        self.active_contexts = {}
        
    async def get_trip_context(self, trip_id: str) -> TripContext:
        """Gather comprehensive context for AI operations"""
        return TripContext(
            trip_profile=await self.data.get_trip_profile(trip_id),
            current_location=await self.location.get_current_location(),
            recent_transactions=await self.data.get_recent_transactions(trip_id),
            budget_status=await self.budget.get_current_status(trip_id),
            user_preferences=await self.user.get_preferences(),
            local_context=await self.external.get_destination_context()
        )
```

### User Learning & Personalization
```python
class UserLearningEngine:
    async def update_user_patterns(
        self, 
        user_id: str, 
        transaction: Transaction,
        user_feedback: Optional[UserFeedback] = None
    ):
        """Learn from user behavior to improve AI accuracy"""
        
        # Track categorization accuracy
        if user_feedback and user_feedback.corrected_category:
            await self.learning_db.record_correction(
                user_id, transaction, user_feedback.corrected_category
            )
        
        # Update spending pattern models
        await self.patterns_db.update_user_patterns(user_id, transaction)
        
        # Refine recommendation preferences
        await self.preferences_db.update_recommendation_weights(
            user_id, user_feedback
        )
```

## API Integration Architecture

### Claude API Configuration
```python
from anthropic import AsyncAnthropic

class ClaudeAPIClient:
    def __init__(self, api_key: str):
        self.client = AsyncAnthropic(api_key=api_key)
        
    async def extract_receipt(self, image_data: bytes) -> dict:
        """Optimized receipt extraction"""
        return await self._make_vision_request(
            model="claude-3-sonnet-20240229",
            max_tokens=1500,
            temperature=0.1,  # Low temperature for factual extraction
            system=self.RECEIPT_EXTRACTION_SYSTEM_PROMPT,
            image_data=image_data
        )
        
    async def analyze_budget(self, analysis_data: dict) -> dict:
        """Budget analysis and insights"""
        return await self._make_text_request(
            model="claude-3-sonnet-20240229", 
            max_tokens=2000,
            temperature=0.3,  # Slightly higher for creative insights
            system=self.BUDGET_ANALYSIS_SYSTEM_PROMPT,
            user_prompt=self._format_analysis_prompt(analysis_data)
        )
        
    async def chat_response(self, messages: list, tools: list = None) -> dict:
        """Interactive chat with tool use"""
        return await self._make_chat_request(
            model="claude-3-sonnet-20240229",
            max_tokens=1500,
            temperature=0.7,  # Higher temperature for conversational responses
            messages=messages,
            tools=tools
        )
```

### Rate Limiting & Cost Management
```python
class AIServiceManager:
    def __init__(self):
        self.rate_limiter = RateLimiter(
            requests_per_minute=50,  # Conservative Claude API limit
            cost_per_request=0.03    # Estimated cost per request
        )
        self.daily_cost_limit = 100.00  # $100/day budget
        
    async def make_ai_request(self, request_type: str, **kwargs):
        """Managed AI request with cost tracking"""
        
        # Check rate limits
        await self.rate_limiter.acquire()
        
        # Check daily cost budget
        if await self.cost_tracker.get_daily_cost() > self.daily_cost_limit:
            raise CostLimitExceededError()
        
        # Execute request
        result = await self._execute_request(request_type, **kwargs)
        
        # Track cost
        await self.cost_tracker.record_request(request_type, result.usage)
        
        return result
```

## Frontend Integration

### Chat Component Integration
```typescript
// React component for AI chat interface
const AIBudgetChat: React.FC<{tripId: string}> = ({ tripId }) => {
  const [messages, setMessages] = useState<ChatMessage[]>([]);
  const { sendMessage, isLoading } = useAIChat(tripId);
  
  const handleUserMessage = async (message: string) => {
    const response = await sendMessage(message);
    
    // Handle tool calls and data updates
    if (response.toolCalls) {
      // Refresh relevant UI components
      await refreshTripData();
    }
    
    setMessages(prev => [...prev, response.assistantMessage]);
  };
  
  return (
    <ChatInterface 
      messages={messages}
      onSendMessage={handleUserMessage}
      isLoading={isLoading}
      placeholder="Ask about your budget, add expenses, or get recommendations..."
    />
  );
};
```

### Receipt Upload Integration
```typescript
const ReceiptUpload: React.FC<{tripId: string}> = ({ tripId }) => {
  const { uploadReceipt, isProcessing } = useReceiptProcessor(tripId);
  
  const handleImageUpload = async (file: File) => {
    const result = await uploadReceipt(file);
    
    if (result.success) {
      // Show extracted transaction for review
      setExtractedTransaction(result.transaction);
      setShowReviewModal(true);
    }
  };
  
  return (
    <ImageUploader 
      onUpload={handleImageUpload}
      isProcessing={isProcessing}
      acceptedFormats={['image/jpeg', 'image/png', 'application/pdf']}
    />
  );
};
```

## Monitoring & Analytics

### AI Performance Metrics
```python
class AIPerformanceMonitor:
    async def track_receipt_accuracy(
        self, 
        extraction_result: dict, 
        user_corrections: dict
    ):
        """Track OCR accuracy and improvement over time"""
        accuracy_score = self._calculate_field_accuracy(
            extraction_result, user_corrections
        )
        
        await self.metrics.record_gauge(
            'ai_receipt_accuracy', 
            accuracy_score,
            tags={'model': 'claude-3-sonnet'}
        )
    
    async def track_categorization_accuracy(
        self,
        predicted_category: str,
        actual_category: str
    ):
        """Track auto-categorization success rate"""
        is_correct = predicted_category == actual_category
        
        await self.metrics.increment(
            'ai_categorization_accuracy',
            tags={
                'predicted': predicted_category,
                'actual': actual_category,
                'correct': str(is_correct)
            }
        )
```

### Cost Analytics
```python
class AICostAnalytics:
    async def track_daily_costs(self):
        """Monitor AI API costs per feature"""
        costs = await self.cost_tracker.get_feature_costs()
        
        await self.metrics.record_gauge('ai_cost_receipt_processing', costs.receipt_ocr)
        await self.metrics.record_gauge('ai_cost_budget_analysis', costs.budget_analysis)
        await self.metrics.record_gauge('ai_cost_chat_responses', costs.chat_responses)
```

## Error Handling & Fallbacks

### Graceful Degradation
```python
class AIServiceWithFallbacks:
    async def extract_receipt_with_fallback(self, image_data: bytes) -> dict:
        """Receipt extraction with multiple fallback strategies"""
        
        try:
            # Primary: Claude vision API
            return await self.claude_client.extract_receipt(image_data)
            
        except AnthropicAPIError as e:
            logger.warning(f"Claude API failed: {e}")
            
            # Fallback 1: OCR + keyword matching
            try:
                return await self.fallback_ocr.extract_receipt(image_data)
            except Exception as e:
                logger.warning(f"Fallback OCR failed: {e}")
                
                # Fallback 2: Manual entry prompt
                return {
                    'status': 'manual_entry_required',
                    'raw_text': await self.basic_ocr.extract_text(image_data),
                    'suggested_fields': await self.heuristic_parser.parse_text(text)
                }
```

---

This AI Interaction Model provides comprehensive integration of Claude throughout the Universal Memory Travel Companion system, ensuring intelligent, context-aware assistance for budget management and travel planning.