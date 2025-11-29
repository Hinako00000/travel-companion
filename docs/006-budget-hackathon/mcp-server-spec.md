# MCP Server Specification - Universal Memory Travel Companion

## Overview

The Model Context Protocol (MCP) server provides the core backend functionality for the Universal Memory Travel Companion system. It extends the existing MCP infrastructure with travel-specific tools and enhanced data operations.

## Architecture

### Current MCP Server Foundation
- **Location**: `src/mcp/server.py`
- **Framework**: FastAPI with WebSocket support
- **Authentication**: JWT-based with user permissions
- **Data Sources**: File system, structured memory
- **Rate Limiting**: Token bucket implementation
- **Security**: Audit logging, tenant isolation

### Extended Architecture for Travel Companion

```
MCP Server (FastAPI)
├── Travel Tools
│   ├── Trip Management
│   ├── Budget Operations  
│   ├── Transaction Processing
│   └── AI-Powered Analysis
├── Data Layer
│   ├── Structured File System
│   ├── Real-time Indexing
│   └── Search Integration
├── AI Integration
│   ├── Claude API Client
│   ├── Receipt OCR
│   └── Budget Analysis
└── WebSocket Manager
    ├── Real-time Updates
    └── Frontend Notifications
```

## MCP Tools Specification

### Core Travel Tools

#### 1. Trip Management Tools

**`um_create_trip`**
```json
{
  "name": "um_create_trip", 
  "description": "Create a new trip with budget and preferences",
  "input_schema": {
    "type": "object",
    "properties": {
      "destination": {"type": "string"},
      "start_date": {"type": "string", "format": "date"},
      "end_date": {"type": "string", "format": "date"}, 
      "total_budget": {"type": "number"},
      "currency": {"type": "string", "default": "USD"},
      "companions": {"type": "array", "items": {"type": "string"}},
      "budget_categories": {
        "type": "object",
        "properties": {
          "accommodation": {"type": "number"},
          "food": {"type": "number"},
          "transport": {"type": "number"}, 
          "activities": {"type": "number"},
          "shopping": {"type": "number"},
          "other": {"type": "number"}
        }
      }
    },
    "required": ["destination", "start_date", "end_date", "total_budget"]
  }
}
```

**`um_update_trip`**
```json
{
  "name": "um_update_trip",
  "description": "Update trip details and budget categories", 
  "input_schema": {
    "type": "object",
    "properties": {
      "trip_id": {"type": "string"},
      "updates": {
        "type": "object",
        "properties": {
          "destination": {"type": "string"},
          "dates": {"type": "object"},
          "budget_categories": {"type": "object"},
          "preferences": {"type": "object"}
        }
      }
    },
    "required": ["trip_id", "updates"]
  }
}
```

**`um_list_trips`** (Enhanced)
```json
{
  "name": "um_list_trips",
  "description": "List all trips with filtering and pagination",
  "input_schema": {
    "type": "object", 
    "properties": {
      "status": {"type": "string", "enum": ["planned", "active", "completed"]},
      "date_range": {"type": "object"},
      "limit": {"type": "number", "default": 20},
      "offset": {"type": "number", "default": 0}
    }
  }
}
```

#### 2. Budget Management Tools

**`um_get_trip_budget`** (Enhanced)
```json
{
  "name": "um_get_trip_budget",
  "description": "Get comprehensive budget analysis for a trip",
  "input_schema": {
    "type": "object",
    "properties": {
      "trip_id": {"type": "string"},
      "include_transactions": {"type": "boolean", "default": false},
      "include_predictions": {"type": "boolean", "default": true}
    },
    "required": ["trip_id"]
  }
}
```

**`um_update_budget_category`**
```json
{
  "name": "um_update_budget_category",
  "description": "Update budget allocation for a specific category",
  "input_schema": {
    "type": "object",
    "properties": {
      "trip_id": {"type": "string"},
      "category": {"type": "string"},
      "planned_amount": {"type": "number"},
      "notes": {"type": "string"}
    },
    "required": ["trip_id", "category", "planned_amount"]
  }
}
```

#### 3. Transaction Processing Tools

**`um_add_transaction`**
```json
{
  "name": "um_add_transaction", 
  "description": "Add a new expense transaction",
  "input_schema": {
    "type": "object",
    "properties": {
      "trip_id": {"type": "string"},
      "amount": {"type": "number"},
      "currency": {"type": "string"},
      "merchant": {"type": "string"},
      "category": {"type": "string"},
      "subcategory": {"type": "string"},
      "date": {"type": "string", "format": "date-time"},
      "location": {"type": "object"},
      "payment_method": {"type": "string"},
      "receipt_image_url": {"type": "string"},
      "notes": {"type": "string"},
      "tags": {"type": "array", "items": {"type": "string"}}
    },
    "required": ["amount", "currency", "merchant", "category"]
  }
}
```

**`um_get_trip_transactions`**
```json
{
  "name": "um_get_trip_transactions",
  "description": "Get transactions for a trip with filtering",
  "input_schema": {
    "type": "object", 
    "properties": {
      "trip_id": {"type": "string"},
      "category": {"type": "string"},
      "date_range": {"type": "object"},
      "min_amount": {"type": "number"},
      "max_amount": {"type": "number"},
      "limit": {"type": "number", "default": 50},
      "sort": {"type": "string", "enum": ["date", "amount", "category"]}
    },
    "required": ["trip_id"]
  }
}
```

#### 4. AI-Powered Analysis Tools

**`um_analyze_spending_patterns`**
```json
{
  "name": "um_analyze_spending_patterns",
  "description": "AI analysis of spending patterns and insights",
  "input_schema": {
    "type": "object",
    "properties": {
      "trip_id": {"type": "string"},
      "analysis_type": {
        "type": "string", 
        "enum": ["daily", "category", "location", "comparative"]
      },
      "include_recommendations": {"type": "boolean", "default": true}
    },
    "required": ["trip_id"]
  }
}
```

**`um_extract_receipt_transaction`**
```json
{
  "name": "um_extract_receipt_transaction",
  "description": "Extract transaction data from receipt image using Claude",
  "input_schema": {
    "type": "object",
    "properties": {
      "image_data": {"type": "string", "description": "base64 encoded image"},
      "trip_id": {"type": "string"},
      "auto_categorize": {"type": "boolean", "default": true}
    },
    "required": ["image_data"]
  }
}
```

**`um_get_budget_recommendations`**
```json
{
  "name": "um_get_budget_recommendations", 
  "description": "AI-generated budget recommendations and alerts",
  "input_schema": {
    "type": "object",
    "properties": {
      "trip_id": {"type": "string"},
      "recommendation_type": {
        "type": "string",
        "enum": ["reallocation", "savings", "alerts", "optimization"]
      }
    },
    "required": ["trip_id"]
  }
}
```

#### 5. Data Integration Tools

**`um_sync_gmail_receipts`**
```json
{
  "name": "um_sync_gmail_receipts",
  "description": "Sync and process receipts from Gmail",
  "input_schema": {
    "type": "object",
    "properties": {
      "trip_id": {"type": "string"},
      "date_range": {"type": "object"},
      "auto_process": {"type": "boolean", "default": true}
    }
  }
}
```

**`um_sync_limitless_transcripts`**
```json
{
  "name": "um_sync_limitless_transcripts",
  "description": "Sync and analyze LimitlessAI transcripts for travel expenses",
  "input_schema": {
    "type": "object", 
    "properties": {
      "trip_id": {"type": "string"},
      "date_range": {"type": "object"},
      "extract_expenses": {"type": "boolean", "default": true}
    }
  }
}
```

## Data Access Layer

### File System Structure
```
data/memory/structured/
├── travel/
│   ├── trips/
│   │   ├── trip_[id].yaml
│   │   └── trip_[id]_preferences.yaml
│   ├── locations/
│   │   └── location_[trip_id]_[name].yaml
│   └── itineraries/
│       └── itinerary_[trip_id].yaml
├── finance/
│   ├── transactions/
│   │   ├── tx_[source]_[id].yaml 
│   │   └── tx_manual_[id].yaml
│   ├── budgets/
│   │   └── budget_[trip_id].yaml
│   └── receipts/
│       └── receipt_[tx_id]/
```

### Data Models Integration

**Trip Profile Loading**
```python
def load_trip_profile(trip_id: str) -> TripProfile:
    """Load complete trip profile from structured data"""
    trip_path = f"structured/travel/trips/trip_{trip_id}.yaml"
    budget_path = f"structured/finance/budgets/budget_{trip_id}.yaml"
    # Combine trip + budget + preferences + transactions
```

**Transaction Aggregation** 
```python
def get_trip_transactions(trip_id: str, filters: dict) -> List[Transaction]:
    """Load and filter transactions for trip"""
    # Search structured/finance/transactions/ 
    # Filter by trip_id and apply date/category filters
```

## AI Integration Layer

### Claude API Integration

**Receipt Processing Pipeline**
```python
class ReceiptProcessor:
    def __init__(self, claude_api_key: str):
        self.claude = AnthropicClient(api_key)
        
    async def extract_transaction(self, image_data: bytes) -> TransactionData:
        """Extract structured transaction data from receipt image"""
        prompt = self._build_extraction_prompt()
        response = await self.claude.vision_completion(
            image=image_data,
            prompt=prompt,
            max_tokens=1000
        )
        return self._parse_extraction_response(response)
```

**Budget Analysis Engine**
```python
class BudgetAnalyzer:
    async def analyze_spending_patterns(
        self, 
        trip_id: str, 
        analysis_type: str
    ) -> AnalysisResult:
        """Generate AI-powered spending insights"""
        transactions = self.data_layer.get_trip_transactions(trip_id)
        budget = self.data_layer.get_trip_budget(trip_id)
        
        analysis_prompt = self._build_analysis_prompt(
            transactions, budget, analysis_type
        )
        
        response = await self.claude.completion(
            prompt=analysis_prompt,
            max_tokens=2000
        )
        
        return self._parse_analysis_response(response)
```

## WebSocket Real-time Updates

### Event Types
```python
class TripEvent(BaseEvent):
    trip_id: str
    event_type: Literal[
        "transaction_added", 
        "budget_updated", 
        "receipt_processed",
        "analysis_completed"
    ]
    data: dict
```

### Subscription Management
```python
# Client subscribes to trip updates
await websocket.subscribe(f"trip:{trip_id}")

# Server publishes updates
await websocket.publish(TripEvent(
    trip_id=trip_id,
    event_type="transaction_added", 
    data=transaction_data
))
```

## Error Handling & Validation

### Input Validation
```python
class TripInputValidator:
    def validate_create_trip(self, data: dict) -> ValidationResult:
        # Validate date ranges, budget allocations, currency codes
        
    def validate_transaction(self, data: dict) -> ValidationResult:
        # Validate amounts, categories, required fields
```

### Error Response Format
```json
{
  "error": {
    "code": "INVALID_TRIP_DATES",
    "message": "End date must be after start date",
    "field": "end_date",
    "suggestion": "Adjust the end date to be after 2025-11-01"
  }
}
```

## Security & Performance

### Authorization
```python
@requires_permission("trip:read")
async def get_trip_budget(trip_id: str, user: AuthenticatedUser):
    # Verify user owns trip or has shared access
    if not await trip_access_manager.can_access(user.id, trip_id):
        raise UnauthorizedError()
```

### Caching Strategy
```python
@cache(ttl=300)  # 5-minute cache
async def get_trip_budget_summary(trip_id: str):
    # Cache budget summaries for performance
    
@cache_invalidate("trip_budget:*")
async def add_transaction(transaction_data: dict):
    # Invalidate relevant caches on updates
```

### Rate Limiting
```python
# Extend existing rate limiter for AI operations
@rate_limit(requests=10, window=60)  # 10 AI requests per minute
async def extract_receipt_transaction():
    # Protect against Claude API quota exhaustion
```

## Implementation Priority

### Phase 1: Core Tools (Week 1)
1. `um_create_trip`
2. `um_add_transaction`  
3. `um_get_trip_budget` (enhanced)
4. `um_list_trips` (enhanced)

### Phase 2: AI Integration (Week 2)
1. `um_extract_receipt_transaction`
2. `um_analyze_spending_patterns`
3. Claude API client implementation

### Phase 3: Data Sync (Week 3)
1. `um_sync_gmail_receipts`
2. `um_sync_limitless_transcripts`
3. Real-time WebSocket events

### Phase 4: Advanced Features (Week 4)
1. `um_get_budget_recommendations`
2. Advanced filtering and search
3. Performance optimization

## Testing Strategy

### Unit Tests
```python
# Test each MCP tool independently
def test_create_trip_valid_input():
def test_add_transaction_validation():
def test_receipt_extraction_accuracy():
```

### Integration Tests  
```python
# Test full workflows
def test_trip_creation_to_budget_analysis():
def test_gmail_sync_to_transaction_creation():
```

### Performance Tests
```python
# Test scalability
def test_large_transaction_dataset():
def test_concurrent_ai_requests():
```

## Monitoring & Observability

### Metrics Collection
- MCP tool response times
- AI API success rates and latencies
- Transaction processing volume
- User interaction patterns

### Health Checks
```python
@health_check
async def ai_service_health():
    # Verify Claude API connectivity
    
@health_check  
async def data_consistency():
    # Verify structured data integrity
```

---

This MCP server specification provides the foundation for implementing the Universal Memory Travel Companion backend functionality, building upon the existing robust MCP infrastructure while adding travel-specific capabilities and AI integration.