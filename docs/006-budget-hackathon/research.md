# Research: Budget Management Technical Decisions

**Feature**: 006-budget-hackathon
**Purpose**: Document technical research and architectural decisions

## Technology Choices

### 1. Claude API for Transaction Extraction

**Decision**: Use Claude API for extracting structured transaction data from receipts and transcripts

**Alternatives Considered**:
- Local LLM (Ollama/LlamaCPP): Lower cost but worse accuracy for structured extraction
- Rule-based parsing: Fast but brittle, poor accuracy with diverse receipt formats
- OCR + NER models: Complex pipeline, language-specific challenges

**Pros**:
- High accuracy for structured data extraction
- Multilingual support (English/Japanese receipts)
- Handles diverse receipt formats well
- Consistent JSON output format

**Cons**:
- API costs ($0.003/1K input tokens, $0.015/1K output tokens)
- Rate limits (20 requests/minute for tier 1)
- Network dependency

**Mitigation**:
- Batch processing to reduce API calls
- Caching for duplicate receipts
- Graceful degradation to manual entry

### 2. YAML for Transaction Storage

**Decision**: Store individual transactions as YAML files following Universal Memory conventions

**Alternatives Considered**:
- SQLite database: Better for queries but breaks UM local-first philosophy
- JSON files: Valid but YAML is more readable and follows UM patterns
- Single aggregated file: Simpler but poor for concurrent access and version control

**Pros**:
- Consistent with Universal Memory file-based approach
- Human-readable and editable
- Version control friendly
- Atomic operations per transaction

**Cons**:
- Slower for complex queries across many transactions
- File system overhead for many small files

**Design Pattern**: Follow `structured/travel/trips/{trip-id}/transactions/{tx-id}.yaml` pattern

### 3. Fixed Exchange Rates (MVP)

**Decision**: Use manually configured fixed exchange rates for currency conversion

**Alternatives Considered**:
- Real-time API (XE, Fixer.io): More accurate but adds complexity and costs
- Historical rates database: Accurate for past dates but requires maintenance
- No conversion (keep native currencies): Simpler but breaks budget aggregation

**MVP Justification**:
- Budget management typically uses "planning rates" not daily fluctuations
- Reduces external dependencies and costs
- Sufficient accuracy for travel budgeting use case
- Can be extended to API-based rates later

**Implementation**:
```yaml
# config/exchange_rates.yaml
base_currency: "USD"
rates:
  JPY: 0.0067  # 1 JPY = 0.0067 USD (Nov 2025 approximate)
  EUR: 1.09    # 1 EUR = 1.09 USD
last_updated: "2025-11-29"
```

### 4. Category Mapping Strategy

**Decision**: Use predefined category list with AI-assisted mapping and manual override

**Categories**: `food`, `transport`, `accommodation`, `entertainment`, `shopping`, `other`

**Rationale**:
- Simple enough for clear budget planning
- Comprehensive enough for typical travel expenses
- Maps well to common travel budgeting practices
- AI can reliably classify into these broad categories

**Mapping Approach**:
1. Claude API suggests category based on merchant name and transaction context
2. Rule-based fallbacks for common patterns (e.g., "hotel" → accommodation)
3. Manual override capability for edge cases
4. Learning from user corrections (future enhancement)

### 5. Trip Association Logic

**Decision**: Multi-tier approach for linking transactions to trips

**Tier 1**: Explicit trip_id in transaction (manual entry, structured sources)
**Tier 2**: Date range matching (transaction date within trip start/end dates)  
**Tier 3**: Location matching (merchant location matches trip destinations)
**Tier 4**: Manual assignment via CLI tools

**Implementation**:
```python
def associate_transaction_with_trip(transaction: dict, trips: List[dict]) -> str:
    # Tier 1: Explicit trip_id
    if transaction.get('trip_id'):
        return transaction['trip_id']
    
    # Tier 2: Date range matching
    tx_date = parse_datetime(transaction['date'])
    for trip in trips:
        if trip['start_date'] <= tx_date <= trip['end_date']:
            return trip['id']
    
    # Tier 3: Location matching
    merchant_location = transaction.get('merchant', {}).get('address', '')
    for trip in trips:
        for destination in trip.get('destinations', []):
            if destination.lower() in merchant_location.lower():
                return trip['id']
    
    # Tier 4: Return None for manual assignment
    return None
```

## Integration Patterns

### 1. Gmail Integration

**Approach**: Extend existing `src/ingest/connectors/gmail_connector.py`

**Receipt Identification**:
```python
def is_receipt_email(email: dict) -> bool:
    subject = email.get('subject', '').lower()
    content = email.get('content', '').lower()
    
    # High confidence indicators
    receipt_keywords = ['receipt', 'invoice', 'purchase confirmation', 'payment confirmation']
    if any(keyword in subject for keyword in receipt_keywords):
        return True
    
    # Financial pattern matching
    financial_patterns = [
        r'total[:\s]+[¥$€£]\d+',
        r'amount[:\s]+[¥$€£]\d+', 
        r'paid[:\s]+[¥$€£]\d+',
        r'charged[:\s]+[¥$€£]\d+'
    ]
    financial_matches = sum(1 for pattern in financial_patterns 
                           if re.search(pattern, content, re.IGNORECASE))
    
    return financial_matches >= 2
```

**Processing Pipeline**:
1. Gmail connector fetches emails with date range filter
2. Receipt detection filters relevant emails  
3. Claude extraction processes each receipt
4. Transaction YAML files created with confidence scores
5. Budget recalculation triggered

### 2. LimitlessAI Integration

**Approach**: Extend existing `src/ingest/connectors/limitlessai_connector.py`

**Spending Detection**:
```python
def detect_spending_events(transcript: str) -> List[dict]:
    patterns = [
        r'paid\s+[¥$€£]?(\d+(?:,\d{3})*)',
        r'spent\s+[¥$€£]?(\d+(?:,\d{3})*)',
        r'cost\s+[¥$€£]?(\d+(?:,\d{3})*)', 
        r'[¥$€£](\d+(?:,\d{3})*)\s+for\s+(.+)',
        r'bought\s+(.+)\s+for\s+[¥$€£]?(\d+(?:,\d{3})*)'
    ]
    
    events = []
    for pattern in patterns:
        for match in re.finditer(pattern, transcript, re.IGNORECASE):
            context_start = max(0, match.start() - 50)
            context_end = min(len(transcript), match.end() + 50)
            
            events.append({
                'amount_text': match.group(0),
                'amount': parse_amount(match.group(1)),
                'context': transcript[context_start:context_end],
                'position': match.start()
            })
    
    return events
```

**Context Enrichment**:
- Use surrounding transcript context for merchant/category inference
- Leverage timestamp and location metadata from LimitlessAI
- Cross-reference with trip itinerary for better association

### 3. MCP Server Integration

**Extension Pattern**: Add budget data source to existing MCP architecture

**File**: `src/mcp/datasources/budget_datasource.py`
```python
class BudgetDataSource(BaseDataSource):
    def __init__(self, config: DataSourceConfig):
        super().__init__(config)
        self.budget_calculator = BudgetCalculator()
    
    async def handle_tool_call(self, name: str, args: dict) -> dict:
        if name == "um_get_trip_budget":
            return await self._get_trip_budget(args['trip_id'], args)
        elif name == "um_list_trip_transactions": 
            return await self._list_trip_transactions(args['trip_id'], args)
        else:
            raise ValueError(f"Unknown tool: {name}")
```

**Tool Registration**:
```typescript
// MCP tool schema for um_get_trip_budget
{
  name: "um_get_trip_budget",
  description: "Get comprehensive budget information for a specific trip",
  inputSchema: {
    type: "object", 
    properties: {
      trip_id: {type: "string", description: "Trip identifier"},
      include_transactions: {type: "boolean", default: true, description: "Include recent transactions"},
      transaction_limit: {type: "number", default: 10, description: "Number of recent transactions"},
      currency: {type: "string", description: "Currency for amounts (defaults to trip currency)"}
    },
    required: ["trip_id"]
  }
}
```

## Performance Considerations

### 1. Transaction Volume Scaling

**Current Assumption**: ~100-500 transactions per trip (heavy traveler, long trip)

**Optimization Strategies**:
- Lazy loading of transaction files
- Pagination for transaction listing
- Caching of budget calculations
- Incremental updates instead of full recalculation

**File Organization**:
```
transactions/
├── 2025-01/     # Month-based subdirectories for large volumes
│   ├── 2025-01-15-143022-a1b2c3.yaml
│   └── ...
└── 2025-02/
    └── ...
```

### 2. Claude API Optimization

**Rate Limit Management**:
- 20 requests/minute for Tier 1 users
- Batch multiple receipts in single API call when possible
- Implement exponential backoff retry logic

**Cost Optimization**:
- Estimated cost: $0.05-0.10 per receipt extraction
- Cache extraction results to avoid reprocessing
- Use shorter prompts and structured outputs

**Prompt Engineering**:
```python
TRANSACTION_EXTRACTION_PROMPT = """
Extract transaction data from this receipt. Return only JSON:
{
  "amount": <number>,
  "currency": "<ISO code>", 
  "merchant_name": "<string>",
  "category": "<food|transport|accommodation|entertainment|shopping|other>",
  "date": "<ISO datetime>",
  "confidence": <0.0-1.0>
}

Receipt:
{receipt_content}
"""
```

### 3. File System Performance

**Transaction File Strategy**:
- Individual YAML files for atomicity and version control
- Directory structure optimization for filesystem performance
- Indexing for common queries (by date, by category)

**Budget Calculation Caching**:
- Cache budget.yaml until transactions change
- Use file modification timestamps for cache invalidation
- Store calculation metadata for debugging

## Security and Privacy

### 1. Financial Data Protection

**Local Storage**:
- All transaction data stored locally (no cloud sync by default)
- Standard file system permissions (600 for sensitive files)
- Optional encryption for transaction files (future enhancement)

**API Security**:
- Claude API key stored in secure configuration
- No financial data sent to external services except Claude extraction
- Audit logging for all financial data access

### 2. Source Data Handling

**Email Privacy**:
- Only process receipts, not personal emails
- Store references (thread IDs) not full email content
- Option to exclude personal/sensitive receipts

**Transcript Privacy**:
- Process only spending-related segments
- Option to review extractions before saving
- Clear data lineage from source to transaction

## Error Handling and Reliability

### 1. Extraction Failures

**Graceful Degradation**:
- Continue processing other receipts if one fails
- Save partial extractions with low confidence scores
- Provide manual entry fallback for failed extractions

**Error Recovery**:
- Retry logic with exponential backoff
- Queue failed extractions for later retry
- Alert user to persistent failures

### 2. Data Consistency

**Transaction Integrity**:
- Atomic file writes (write to temp file, then rename)
- Schema validation before saving
- Backup copies before destructive operations

**Budget Calculation Reliability**:
- Always recalculate from source transactions
- Validate mathematical consistency (planned - actual = remaining)
- Detect and flag anomalies (negative remaining budget, etc.)

## Future Enhancements

### 1. Machine Learning Improvements

**Category Classification**:
- Train custom model on user corrections
- Improve accuracy for specific user patterns
- Support for custom categories

**Duplicate Detection**:
- Fuzzy matching for similar transactions
- Cross-source duplicate detection
- User feedback loop for improving detection

### 2. Advanced Features

**Multi-Currency Improvements**:
- Real-time exchange rate APIs
- Historical rates for accurate conversion
- Multi-currency budget planning

**Analytics and Insights**:
- Spending pattern analysis
- Budget variance analysis
- Predictive budgeting for future trips

**Integration Expansions**:
- Credit card API integration
- Receipt photo processing (OCR)
- Banking transaction imports

## Technology Stack Summary

**Core Technologies**:
- Python 3.11+ for extraction and calculation logic
- YAML for data storage (consistent with Universal Memory)
- Claude API for AI-powered extraction
- Existing MCP server architecture for tool integration

**Dependencies**:
- `anthropic` - Claude API client
- `pyyaml` - YAML file handling
- `pydantic` - Data validation and serialization
- `python-dateutil` - Date parsing and manipulation

**Development Tools**:
- `pytest` - Testing framework
- `ruff` - Code linting and formatting
- `mypy` - Type checking

## Next.js Frontend Considerations

### 1. Framework Selection Rationale

**Decision**: Use Next.js 14+ with App Router for the travel companion frontend

**Alternatives Considered**:
- Plain React SPA: Simpler but lacks SSR, routing, and API routes
- Remix: Great developer experience but smaller ecosystem
- Vue/Nuxt: Different team expertise requirements
- SvelteKit: Performance benefits but smaller community

**Pros**:
- Server-side rendering for better SEO and initial load
- Built-in API routes for MCP integration layer
- File-system based routing matches our YAML structure philosophy
- Strong TypeScript support
- Excellent developer experience with hot reload
- Built-in optimization (image, bundle, etc.)

**Cons**:
- Additional complexity compared to SPA
- Learning curve for App Router patterns
- Build step required for development

### 2. State Management Strategy

**Decision**: React Server Components + Zustand for client state

**Rationale**:
- Server Components reduce client bundle size
- Zustand provides simple global state without Redux complexity
- MCP real-time updates fit well with Zustand's subscription pattern

**Architecture**:
```typescript
// Trip state store
interface TripStore {
  currentTrip: Trip | null;
  budget: BudgetSummary | null;
  transactions: Transaction[];
  setCurrentTrip: (trip: Trip) => void;
  updateBudget: (budget: BudgetSummary) => void;
  addTransaction: (transaction: Transaction) => void;
}

const useTripStore = create<TripStore>((set) => ({
  currentTrip: null,
  budget: null,
  transactions: [],
  setCurrentTrip: (trip) => set({ currentTrip: trip }),
  updateBudget: (budget) => set({ budget }),
  addTransaction: (transaction) => set((state) => ({ 
    transactions: [...state.transactions, transaction] 
  })),
}));
```

### 3. Component Architecture

**Decision**: Server Components for data fetching + Client Components for interactions

**Pattern**:
```typescript
// Server Component for initial data
export default async function TripDashboard({ 
  params: { tripId } 
}: { 
  params: { tripId: string } 
}) {
  const trip = await getTripData(tripId);
  const budget = await getBudgetSummary(tripId);
  
  return (
    <div>
      <TripHeader trip={trip} />
      <BudgetOverview budget={budget} />
      <TransactionList tripId={tripId} />
    </div>
  );
}

// Client Component for interactions
'use client';
export function TransactionList({ tripId }: { tripId: string }) {
  const { transactions, addTransaction } = useTransactions(tripId);
  
  return (
    <div>
      <AddTransactionForm onAdd={addTransaction} />
      {transactions.map(tx => <TransactionCard key={tx.id} transaction={tx} />)}
    </div>
  );
}
```

### 4. MCP Integration Layer

**Decision**: Next.js API routes as MCP client proxy

**Architecture**:
```typescript
// pages/api/trips/[tripId]/budget.ts
export async function GET(request: Request, { params }: { params: { tripId: string } }) {
  const mcpClient = await getMCPClient();
  
  try {
    const result = await mcpClient.callTool('um_get_trip_budget', {
      trip_id: params.tripId,
      include_transactions: true
    });
    
    return Response.json({ success: true, data: result });
  } catch (error) {
    return Response.json({ 
      success: false, 
      error: { code: 'MCP_ERROR', message: error.message } 
    }, { status: 500 });
  }
}
```

**Benefits**:
- Abstracts MCP protocol complexity from frontend
- Provides REST-like interface familiar to frontend developers
- Enables request/response transformation and validation
- Centralizes error handling and retry logic

### 5. Real-time Updates Architecture

**Decision**: WebSocket connection with automatic reconnection

**Implementation**:
```typescript
// hooks/useRealtimeUpdates.ts
export function useRealtimeUpdates(tripId: string) {
  const updateBudget = useTripStore(state => state.updateBudget);
  const addTransaction = useTripStore(state => state.addTransaction);
  
  useEffect(() => {
    const ws = new WebSocket(process.env.NEXT_PUBLIC_WS_URL!);
    
    ws.onopen = () => {
      ws.send(JSON.stringify({
        type: 'subscribe',
        channel: `trip:${tripId}`
      }));
    };
    
    ws.onmessage = (event) => {
      const { type, data } = JSON.parse(event.data);
      
      switch (type) {
        case 'budget:updated':
          updateBudget(data);
          break;
        case 'transaction:added':
          addTransaction(data);
          break;
      }
    };
    
    // Auto-reconnection logic
    ws.onclose = () => {
      setTimeout(() => {
        // Recursive reconnection
        useRealtimeUpdates(tripId);
      }, 5000);
    };
    
    return () => ws.close();
  }, [tripId, updateBudget, addTransaction]);
}
```

### 6. Mobile-First Design Strategy

**Decision**: Progressive Web App (PWA) with mobile-optimized UI

**Rationale**:
- Travel companion apps are primarily used on mobile
- PWA provides app-like experience without app store
- Offline capability crucial for travel scenarios

**Key Features**:
- Responsive design with mobile breakpoints
- Touch-friendly interactions (swipe, tap, long-press)
- Offline transaction entry with sync when online
- Native sharing for receipts and trip summaries

**UI Patterns**:
```typescript
// Mobile-optimized components
export function MobileBudgetCard({ budget }: { budget: BudgetSummary }) {
  return (
    <div className="rounded-lg bg-white p-4 shadow-sm">
      <div className="flex items-center justify-between">
        <h3 className="text-lg font-semibold">Budget Status</h3>
        <BudgetStatusBadge status={budget.status} />
      </div>
      
      <div className="mt-4">
        <ProgressBar 
          value={budget.percentage_spent} 
          max={100}
          className="h-2"
        />
        <div className="mt-2 flex justify-between text-sm text-gray-600">
          <span>Spent: {formatCurrency(budget.total_spent)}</span>
          <span>Remaining: {formatCurrency(budget.total_remaining)}</span>
        </div>
      </div>
    </div>
  );
}
```

### 7. Performance Optimization

**Image Optimization**:
- Next.js Image component for receipt images
- Automatic format conversion (WebP, AVIF)
- Lazy loading for transaction lists
- Image compression pipeline

**Bundle Optimization**:
- Dynamic imports for heavy components
- Tree shaking for unused AI features
- Code splitting by route
- Service worker for caching

**Data Loading**:
- Server-side rendering for initial data
- Optimistic updates for better UX
- Background data prefetching
- Intelligent caching strategy

### 8. Accessibility and Internationalization

**Accessibility (a11y)**:
- ARIA labels for financial data
- Keyboard navigation support
- Screen reader compatibility
- High contrast mode support

**Internationalization (i18n)**:
- Multi-language support (English, Japanese initially)
- Currency formatting based on locale
- Date/time localization
- Right-to-left language preparation

**Implementation**:
```typescript
// utils/i18n.ts
export const formatCurrency = (amount: number, currency: string, locale: string) => {
  return new Intl.NumberFormat(locale, {
    style: 'currency',
    currency: currency,
  }).format(amount);
};

export const formatDate = (date: string, locale: string) => {
  return new Intl.DateTimeFormat(locale, {
    year: 'numeric',
    month: 'short',
    day: 'numeric',
  }).format(new Date(date));
};
```

### 9. Testing Strategy for Frontend

**Component Testing**:
- React Testing Library for component behavior
- MSW (Mock Service Worker) for API mocking
- Jest for unit tests

**Integration Testing**:
- Playwright for E2E testing
- Test real MCP integration in staging environment
- Receipt upload and processing workflows

**Visual Regression Testing**:
- Chromatic for component visual diffs
- Mobile viewport testing
- Dark/light theme testing

### 10. Deployment and DevOps

**Deployment Strategy**:
- Vercel for optimal Next.js hosting
- Environment-based configuration
- Preview deployments for feature branches

**Environment Configuration**:
```typescript
// next.config.js
const nextConfig = {
  env: {
    MCP_SERVER_URL: process.env.MCP_SERVER_URL,
    WEBSOCKET_URL: process.env.WEBSOCKET_URL,
    AI_API_ENDPOINT: process.env.AI_API_ENDPOINT,
  },
  images: {
    domains: ['storage.universal-memory.com'],
  },
};
```

**CI/CD Pipeline**:
- GitHub Actions for build and test
- Automated deployment to staging
- Production deployment after manual approval

## Full-Stack Integration Considerations

### 1. Development Workflow

**Local Development Setup**:
```bash
# Terminal 1: Start MCP server
cd src/mcp
python -m uvicorn server:app --reload --port 3001

# Terminal 2: Start Next.js dev server  
cd frontend
npm run dev

# Terminal 3: Start WebSocket server
cd src/mcp/realtime
python realtime_server.py
```

**API Contract Testing**:
- OpenAPI schema for MCP tools
- Contract testing between frontend and MCP server
- Shared TypeScript types between frontend and backend

### 2. Error Handling Strategy

**Graceful Degradation**:
- Offline mode for basic transaction entry
- Fallback UI when MCP server unavailable
- Manual entry when AI extraction fails

**User Experience**:
- Loading states for all async operations
- Clear error messages with actionable steps
- Retry mechanisms with exponential backoff

### 3. Data Synchronization

**Conflict Resolution**:
- Last-write-wins for simple fields
- User confirmation for significant discrepancies
- Audit trail for all data modifications

**Offline Support**:
- Local storage for offline transactions
- Sync queue for when connection restored
- Conflict detection and resolution

## Technology Stack Summary (Updated)

**Full-Stack Technologies**:
- **Backend**: Python 3.11+ with FastAPI (MCP server)
- **Frontend**: Next.js 14+ with TypeScript and React 18
- **Database**: File-based YAML storage (consistent with Universal Memory)
- **AI**: Claude API for transaction extraction and analysis
- **Real-time**: WebSocket for live updates
- **State Management**: Zustand for client state
- **Styling**: Tailwind CSS for design system
- **Testing**: Jest + React Testing Library + Playwright

**Infrastructure**:
- **Hosting**: Vercel for frontend, local/VPS for MCP server
- **CI/CD**: GitHub Actions
- **Monitoring**: Vercel Analytics + custom metrics
- **Error Tracking**: Sentry for production error monitoring

This comprehensive research provides the technical foundation for implementing a robust, full-stack Universal Memory Travel Companion while maintaining consistency with existing architectural patterns and extending capabilities for modern web application needs.