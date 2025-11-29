# UI Specification: Travel Companion Next.js Frontend

**Feature**: 006-budget-hackathon
**Component**: Frontend (travel-companion-ui)
**Technology**: Next.js 14, TypeScript, Tailwind CSS

## Overview

Next.js フロントエンドは Universal Memory Travel Companion の主要なユーザーインターフェースを提供する。MCPサーバー経由で旅行データと予算情報にアクセスし、Claude との自然言語チャットを統合する。

## Application Structure

### Project Architecture
```
travel-companion-ui/
├── pages/
│   ├── index.tsx                    # Trips List
│   ├── trip/
│   │   └── [tripId]/
│   │       ├── index.tsx            # Trip Dashboard  
│   │       ├── budget.tsx           # Budget Visualization
│   │       ├── transactions.tsx     # Transactions List
│   │       └── chat.tsx             # AI Chat
├── components/
│   ├── layout/
│   │   ├── Layout.tsx
│   │   ├── Header.tsx
│   │   └── Navigation.tsx
│   ├── trips/
│   │   ├── TripCard.tsx
│   │   ├── TripList.tsx
│   │   └── TripStats.tsx
│   ├── budget/
│   │   ├── BudgetOverview.tsx
│   │   ├── BudgetCharts.tsx
│   │   ├── CategoryBreakdown.tsx
│   │   └── BudgetProgress.tsx
│   ├── transactions/
│   │   ├── TransactionTable.tsx
│   │   ├── TransactionFilter.tsx
│   │   ├── TransactionModal.tsx
│   │   └── TransactionSearch.tsx
│   └── chat/
│       ├── ChatUI.tsx
│       ├── MessageBubble.tsx
│       ├── ChatInput.tsx
│       └── TypingIndicator.tsx
├── lib/
│   ├── mcpClient.ts                 # MCP Server integration
│   ├── types.ts                     # TypeScript types
│   └── utils.ts                     # Utility functions
├── styles/
│   └── globals.css                  # Tailwind CSS
├── public/
│   └── assets/
└── next.config.js
```

## Page Specifications

### 1. Home Page (`/`)
**Purpose**: 旅行一覧とダッシュボード概要

#### Layout
```
┌─────────────────────────────────────────────┐
│ Header (Logo, Navigation, Profile)          │
├─────────────────────────────────────────────┤
│ Welcome Section                             │
│   "Your Travel Companion"                  │
│   Quick stats: Total trips, Active budget  │
├─────────────────────────────────────────────┤
│ Active Trips Section                        │
│ ┌─────────┐ ┌─────────┐ ┌─────────┐        │
│ │ Trip A  │ │ Trip B  │ │ Trip C  │        │
│ │ Budget  │ │ Budget  │ │ Budget  │        │
│ │ Status  │ │ Status  │ │ Status  │        │
│ └─────────┘ └─────────┘ └─────────┘        │
├─────────────────────────────────────────────┤
│ Recent Activity                             │
│ • Transaction updates                       │
│ • Budget alerts                             │
│ • Upcoming trips                            │
└─────────────────────────────────────────────┘
```

#### Components Used
- `TripList` - Grid of trip cards
- `TripCard` - Individual trip preview
- `TripStats` - Overall travel statistics

#### Data Requirements
- `listTrips()` from MCP client
- Aggregated budget data across trips
- Recent transaction activity

### 2. Trip Dashboard (`/trip/[tripId]`)
**Purpose**: 単一旅行の包括的ダッシュボード

#### Layout
```
┌─────────────────────────────────────────────┐
│ Trip Header                                 │
│ Tokyo Cherry Blossom 2025                  │
│ Mar 10-14, 2025 • 5 days • 3 companions    │
├─────────────────────────────────────────────┤
│ Budget Overview                   Actions   │
│ ┌─────────┐ ┌─────────┐          ┌─────────┐│
│ │ Total   │ │ Remain  │          │ Add     ││
│ │ ¥150k   │ │ ¥36.5k  │          │ Expense ││
│ │ Planned │ │ 24% left│          └─────────┘│
│ └─────────┘ └─────────┘                     │
├─────────────────────────────────────────────┤
│ Category Breakdown                          │
│ Flight  ██████████ ¥42k / ¥40k (+¥2k over) │
│ Hotel   ████████░░ ¥30k / ¥40k (¥10k left) │
│ Food    ████░░░░░░ ¥9.5k / ¥25k (¥15.5k)   │
│ Activities ░░░░░░░ ¥2k / ¥15k (¥13k left)  │
├─────────────────────────────────────────────┤
│ Recent Transactions          View All →     │
│ • ¥2,800 Ramen Nagi (Food) - 2 hours ago   │
│ • ¥3,200 Sushi Jiro (Food) - Yesterday     │
│ • ¥1,800 7-Eleven (Food) - Yesterday       │
└─────────────────────────────────────────────┘
```

#### Navigation Tabs
- **Overview** (current page)
- **Budget** - Detailed budget analysis
- **Transactions** - Full transaction history
- **Chat** - AI assistant

#### Components Used
- `BudgetOverview` - Summary cards
- `CategoryBreakdown` - Progress bars with amounts
- `TransactionTable` - Recent transactions list

#### Data Requirements
- `getTripContext(tripId)` - Trip details
- `getTripBudget(tripId)` - Budget information
- Recent transactions (limited to 5-10 items)

### 3. Budget Page (`/trip/[tripId]/budget`)
**Purpose**: 詳細な予算分析と可視化

#### Layout
```
┌─────────────────────────────────────────────┐
│ Budget Analysis - Tokyo Cherry Blossom     │
├─────────────────────────────────────────────┤
│ Summary Cards                               │
│ ┌─────────┐ ┌─────────┐ ┌─────────┐        │
│ │ Planned │ │ Spent   │ │ Remain  │        │
│ │ ¥150,000│ │ ¥113,500│ │ ¥36,500 │        │
│ │ 100%    │ │ 75.7%   │ │ 24.3%   │        │
│ └─────────┘ └─────────┘ └─────────┘        │
├─────────────────────────────────────────────┤
│ Charts Section                              │
│ ┌─────────────────┐ ┌─────────────────┐    │
│ │ Planned vs      │ │ Category        │    │
│ │ Actual Bar Chart│ │ Pie Chart       │    │
│ │                 │ │                 │    │
│ │ [Chart]         │ │ [Chart]         │    │
│ │                 │ │                 │    │
│ └─────────────────┘ └─────────────────┘    │
├─────────────────────────────────────────────┤
│ Daily Spending Trend                        │
│ │ ¥25k ┌─┐                                │
│ │ ¥20k │ │ ┌─┐                            │
│ │ ¥15k │ │ │ │ ┌─┐                        │
│ │ ¥10k │ │ │ │ │ │ ┌─┐                    │
│ │ ¥5k  │ │ │ │ │ │ │ │                    │
│ │      └─┴─┴─┴─┴─┴─┴─┘                    │
│ │      M T W T F S S                      │
└─────────────────────────────────────────────┘
```

#### Chart Types
1. **Bar Chart** - Planned vs Actual by category
2. **Pie Chart** - Category distribution  
3. **Line Chart** - Daily spending trend
4. **Progress Bars** - Budget utilization

#### Components Used
- `BudgetCharts` - Chart.js integration
- `BudgetProgress` - Category progress indicators
- `CategoryBreakdown` - Detailed category analysis

#### Interactive Features
- Click categories to filter transactions
- Hover for detailed amounts
- Toggle between currencies
- Date range filtering

### 4. Transactions Page (`/trip/[tripId]/transactions`)
**Purpose**: 取引履歴の詳細管理

#### Layout
```
┌─────────────────────────────────────────────┐
│ Transactions - Tokyo Cherry Blossom        │
├─────────────────────────────────────────────┤
│ Filters & Search                            │
│ Search: [_______________] Category: [All ▼] │
│ Date: [Mar 10-14] Amount: [¥0 - ¥50k]     │
│ [Reset Filters]                             │
├─────────────────────────────────────────────┤
│ Transaction Table                           │
│ Date       │ Merchant      │ Category │ Amount │
│ Mar 15 2PM │ Ramen Nagi    │ Food     │ ¥2,800 │
│ Mar 14 8PM │ Sushi Jiro    │ Food     │ ¥3,200 │
│ Mar 14 3PM │ 7-Eleven      │ Food     │ ¥1,800 │
│ Mar 14 1PM │ Tokyo Metro   │Transport │ ¥400   │
│ Mar 13 7PM │ Izakaya Taro  │ Food     │ ¥4,500 │
│            │               │          │        │
│ [< Prev] Page 1 of 3              [Next >] │
├─────────────────────────────────────────────┤
│ Transaction Summary                         │
│ Total: 45 transactions • ¥113,500 spent    │
│ Average: ¥2,522 per transaction            │
└─────────────────────────────────────────────┘
```

#### Features
- **Sorting** - By date, amount, category, merchant
- **Filtering** - Category, date range, amount range
- **Search** - Merchant name, notes, description
- **Pagination** - Handle large transaction sets
- **Export** - CSV/Excel download

#### Components Used
- `TransactionTable` - Sortable, filterable table
- `TransactionFilter` - Filter controls
- `TransactionSearch` - Search functionality
- `TransactionModal` - Detail view/editing

#### Data Requirements
- All transactions for the trip
- Filtering and pagination parameters
- Transaction categories and metadata

### 5. AI Chat Page (`/trip/[tripId]/chat`)
**Purpose**: Claude AIとの自然言語対話

#### Layout
```
┌─────────────────────────────────────────────┐
│ Chat with Your Travel Assistant             │
├─────────────────────────────────────────────┤
│ Conversation                                │
│ ┌─────────────────────────────────────────┐ │
│ │ User: How much budget do I have left   │ │
│ │ for food?                              │ │
│ │                                        │ │
│ │ Assistant: You have ¥15,500 remaining  │ │
│ │ for food out of your ¥25,000 budget.  │ │
│ │ That's 62% of your food budget left    │ │
│ │ for 2 more days. You're averaging      │ │
│ │ ¥3,167 per day on food so far.        │ │
│ │                                        │ │
│ │ User: Can I afford a ¥5,000 dinner    │ │ 
│ │ tonight?                               │ │
│ │                                        │ │
│ │ Assistant: [Typing...]                 │ │
│ └─────────────────────────────────────────┘ │
├─────────────────────────────────────────────┤
│ Input                                       │
│ ┌─────────────────────────────────────────┐ │
│ │ Ask about your budget, expenses, or     │ │
│ │ travel plans...                         │ │
│ └─────────────────────────────────────────┘ │
│ [Send] [🎤 Voice] [📎 Attach]              │
└─────────────────────────────────────────────┘
```

#### Chat Features
- **Natural language queries** about budget and travel
- **Contextual awareness** of trip details and budget
- **Real-time responses** with typing indicators
- **Message history** persistence
- **Suggested prompts** for common questions

#### Components Used
- `ChatUI` - Main chat container
- `MessageBubble` - Individual messages
- `ChatInput` - Input field with controls
- `TypingIndicator` - "Assistant is typing..."

#### Example Conversations
```
User: "How's my spending looking?"
Assistant: "You're doing great! You've spent ¥113,500 out of ¥150,000 (75.7%) with 1 day remaining. You're slightly over budget on flights but well under on food and activities."

User: "Where did I spend the most?"
Assistant: "Your highest expense was ¥42,000 for flights. Your most frequent category is food with 18 transactions totaling ¥9,500."

User: "Should I buy this ¥8,000 souvenir?"
Assistant: "You have ¥36,500 total remaining and ¥10,000 in your shopping budget. An ¥8,000 souvenir would leave you with ¥2,000 for shopping, which should be fine for your last day."
```

## Component Library

### Core Components

#### TripCard.tsx
**Purpose**: 旅行概要カード

**Props**:
```typescript
interface TripCardProps {
  trip: Trip;
  budget?: Budget;
  onClick?: (tripId: string) => void;
  className?: string;
}
```

**Design**:
```
┌─────────────────────────┐
│ Tokyo Cherry Blossom    │
│ Mar 10-14, 2025         │
│ ──────────────────────  │
│ Budget: ¥113k / ¥150k   │
│ [■■■■■■■░░░] 75%       │
│ 3 companions • 5 days   │
└─────────────────────────┘
```

#### BudgetCharts.tsx  
**Purpose**: Chart.js統合による予算可視化

**Props**:
```typescript
interface BudgetChartsProps {
  budget: Budget;
  chartType: 'bar' | 'pie' | 'line';
  timeRange?: DateRange;
}
```

**Features**:
- Responsive chart sizing
- Interactive tooltips
- Color-coded categories
- Export to image

#### TransactionTable.tsx
**Purpose**: ソート可能な取引テーブル

**Props**:
```typescript
interface TransactionTableProps {
  transactions: Transaction[];
  onSort?: (field: string, direction: 'asc' | 'desc') => void;
  onFilter?: (filters: TransactionFilter) => void;
  pagination?: PaginationProps;
}
```

**Features**:
- Column sorting
- Row selection
- Inline editing
- Mobile-responsive

#### ChatUI.tsx
**Purpose**: Claude AIチャットインターフェース

**Props**:
```typescript
interface ChatUIProps {
  tripId: string;
  tripContext: TripContext;
  onSendMessage?: (message: string) => void;
}
```

**State Management**:
```typescript
interface ChatState {
  messages: ChatMessage[];
  isTyping: boolean;
  context: TripContext;
}
```

## MCP Client Integration

### Client Library (`lib/mcpClient.ts`)

```typescript
export class MCPClient {
  private baseUrl: string;
  
  constructor(baseUrl = process.env.MCP_SERVER_URL) {
    this.baseUrl = baseUrl;
  }

  async listTrips(): Promise<Trip[]> {
    const response = await this.makeRequest('um_list_trips', {});
    return response.trips;
  }

  async getTripContext(tripId: string): Promise<TripContext> {
    const response = await this.makeRequest('um_get_trip_context', {
      trip_id: tripId
    });
    return response;
  }

  async getTripBudget(
    tripId: string, 
    includeTransactions = true
  ): Promise<BudgetResponse> {
    const response = await this.makeRequest('um_get_trip_budget', {
      trip_id: tripId,
      include_transactions: includeTransactions
    });
    return response;
  }

  async getPreferences(): Promise<TravelPreferences> {
    const response = await this.makeRequest('um_get_preferences', {});
    return response;
  }

  private async makeRequest(tool: string, args: any): Promise<any> {
    const response = await fetch(`${this.baseUrl}/mcp`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      },
      body: JSON.stringify({
        tool,
        arguments: args,
      }),
    });

    if (!response.ok) {
      throw new Error(`MCP request failed: ${response.statusText}`);
    }

    return response.json();
  }
}
```

### Type Definitions (`lib/types.ts`)

```typescript
export interface Trip {
  trip_id: string;
  destination: string;
  dates: {
    start: string;
    end: string;
  };
  companions: string[];
  goals: string[];
  constraints: string[];
}

export interface Budget {
  trip_id: string;
  currency: string;
  planned: BudgetCategory;
  actual: BudgetCategory;
  remaining: BudgetCategory;
  last_updated: string;
  transaction_count: number;
}

export interface BudgetCategory {
  total: number;
  by_category: {
    [category: string]: number;
  };
}

export interface Transaction {
  transaction_id: string;
  date: string;
  amount: number;
  currency: string;
  merchant: string;
  category: string;
  method: string;
  trip_id: string;
  source: string;
  note?: string;
}

export interface ChatMessage {
  id: string;
  role: 'user' | 'assistant';
  content: string;
  timestamp: string;
  context?: TripContext;
}
```

## Styling and Design System

### Tailwind Configuration
```javascript
// tailwind.config.js
module.exports = {
  content: [
    './pages/**/*.{js,ts,jsx,tsx}',
    './components/**/*.{js,ts,jsx,tsx}',
  ],
  theme: {
    extend: {
      colors: {
        primary: {
          50: '#f0f9ff',
          500: '#3b82f6',
          600: '#2563eb',
          700: '#1d4ed8',
        },
        success: '#10b981',
        warning: '#f59e0b',
        danger: '#ef4444',
      },
      fontFamily: {
        sans: ['Inter', 'sans-serif'],
      },
    },
  },
  plugins: [
    require('@tailwindcss/forms'),
    require('@tailwindcss/typography'),
  ],
}
```

### Design Tokens
```css
/* styles/globals.css */
:root {
  --color-budget-over: #ef4444;
  --color-budget-warning: #f59e0b;
  --color-budget-good: #10b981;
  
  --shadow-card: 0 1px 3px 0 rgb(0 0 0 / 0.1);
  --shadow-hover: 0 4px 6px -1px rgb(0 0 0 / 0.1);
  
  --spacing-card: 1.5rem;
  --radius-card: 0.75rem;
}
```

### Component Styling Guidelines

**Cards**:
- Consistent padding: `p-6`
- Subtle shadows: `shadow-sm hover:shadow-md`
- Rounded corners: `rounded-lg`

**Buttons**:
- Primary: `bg-blue-600 hover:bg-blue-700`
- Secondary: `bg-gray-100 hover:bg-gray-200`
- Consistent height: `h-10` or `h-12`

**Typography**:
- Headings: `font-semibold text-gray-900`
- Body text: `text-gray-600`
- Labels: `text-sm font-medium text-gray-700`

## State Management

### React Context for Global State
```typescript
// contexts/AppContext.tsx
interface AppContextType {
  trips: Trip[];
  currentTrip?: Trip;
  budget?: Budget;
  loading: boolean;
  error?: string;
}

const AppContext = createContext<AppContextType | undefined>(undefined);

export function AppProvider({ children }: { children: React.ReactNode }) {
  const [state, setState] = useState<AppContextType>({
    trips: [],
    loading: false,
  });

  const mcpClient = useMemo(() => new MCPClient(), []);

  // Context methods...
  
  return (
    <AppContext.Provider value={{ ...state, mcpClient }}>
      {children}
    </AppContext.Provider>
  );
}
```

### Data Fetching Strategy
- **Initial load**: Fetch trips list on app mount
- **Trip details**: Fetch on trip page navigation
- **Real-time updates**: Polling or WebSocket for budget updates
- **Caching**: Use SWR or React Query for cache management

## Mobile Responsiveness

### Breakpoint Strategy
- **Mobile**: `sm` (640px) - Single column layout
- **Tablet**: `md` (768px) - Two column layout
- **Desktop**: `lg` (1024px) - Full three column layout

### Mobile-Specific Adaptations
- **Navigation**: Collapsible hamburger menu
- **Charts**: Simplified mobile versions
- **Tables**: Horizontal scroll with sticky columns
- **Chat**: Full-screen overlay on mobile

## Performance Considerations

### Optimization Strategies
1. **Code Splitting** - Page-based code splitting with Next.js
2. **Image Optimization** - next/image for logos and charts
3. **Lazy Loading** - Components below the fold
4. **Memoization** - React.memo for expensive components
5. **Caching** - MCP response caching with TTL

### Bundle Size Management
- **Tree Shaking** - Import only needed Chart.js components
- **Dynamic Imports** - Load chat component on-demand
- **External Dependencies** - Minimize external library usage

このUI仕様により、ユーザーフレンドリーで高性能なトラベル・コンパニオンアプリケーションを構築できる。