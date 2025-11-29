# Implementation Plan: Universal Memory Travel Companion System

**Feature**: 006-budget-hackathon  
**Timeline**: 8 weeks
**Goal**: Full-stack travel companion system with budget management, MCP server, and Next.js frontend

## Overview

本プランは4つのフェーズでUniversal Memory Travel Companion Systemを構築する：

1. **Backend Infrastructure** - Budget Memory Layer + MCP Server (Week 1-2)
2. **Frontend Development** - Next.js UI + Components (Week 3-4) 
3. **AI Integration** - Claude chat + Context optimization (Week 5-6)
4. **Production & Polish** - Testing + Deployment + Documentation (Week 7-8)

## Phase 1: Backend Infrastructure (Week 1-2)

### Week 1: Budget Memory Layer

#### Day 1-2: Finance Data Models
**Goal**: `structured/finance/` データ構造の確立

**Tasks**:
- [ ] `scripts/extract_transactions_from_gmail.py` 基盤作成
- [ ] Gmail receipt detection heuristics 実装
- [ ] Transaction YAML schema 定義
- [ ] Finance directory structure 作成
- [ ] Unit tests for data models

**Deliverable**: Gmail → Transaction 抽出パイプライン

#### Day 3-4: Claude Integration for Extraction  
**Goal**: Claude APIでreceipt/transcript解析

**Tasks**:
- [ ] Claude API client wrapper 作成
- [ ] Receipt extraction prompt engineering
- [ ] Transaction categorization logic 実装
- [ ] Error handling and rate limiting
- [ ] Sample data でのテスト

**Deliverable**: Claude API → Transaction 変換

#### Day 5-7: LimitlessAI Integration
**Goal**: LimitlessAI transcript → Transaction 抽出

**Tasks**:  
- [ ] `scripts/extract_transactions_from_limitless.py` 作成
- [ ] Spending event detection (regex patterns)
- [ ] Context extraction and merchant inference
- [ ] Trip association logic 実装
- [ ] Confidence scoring 実装

**Deliverable**: LimitlessAI → Transaction パイプライン

### Week 2: MCP Server Extension

#### Day 8-10: Budget Aggregation
**Goal**: `scripts/update_trip_budget.py` 実装

**Tasks**:
- [ ] Trip budget calculation logic 作成
- [ ] Transaction → Trip association 実装
- [ ] Currency conversion (fixed rates) 
- [ ] `budget.yaml` generation 
- [ ] Idempotent update strategy

**Deliverable**: Budget Memory Layer 完成

#### Day 11-14: MCP Server Integration
**Goal**: universal-memory-mcp server 拡張

**Tasks**:
- [ ] `um_get_trip_budget` tool 実装
- [ ] `um_list_trips` に budget info 追加
- [ ] MCP server budget endpoints 作成
- [ ] TypeScript types and schemas 定義
- [ ] Integration tests with existing MCP

**Deliverable**: MCP Server with budget tools

## Phase 2: Frontend Development (Week 3-4)

### Week 3: Next.js Application Foundation

#### Day 15-17: Project Setup & Core Pages
**Goal**: Next.js アプリケーション基盤

**Tasks**:
- [ ] Next.js project 作成 (`travel-companion-ui/`)
- [ ] TypeScript configuration 設定
- [ ] Tailwind CSS setup for styling
- [ ] Layout component 作成
- [ ] Page routing structure 実装

**Pages**:
- [ ] `/` - Trips List
- [ ] `/trip/[tripId]` - Trip Dashboard
- [ ] `/trip/[tripId]/budget` - Budget Visualization

**Deliverable**: Next.js app with basic navigation

#### Day 18-21: MCP Client Integration
**Goal**: Frontend ↔ MCP Server 接続

**Tasks**:
- [ ] MCP client library 作成 (`lib/mcpClient.ts`)
- [ ] `listTrips()` API integration
- [ ] `getTripContext()` API integration  
- [ ] `getTripBudget()` API integration
- [ ] Error handling and loading states
- [ ] TypeScript types for MCP responses

**Deliverable**: MCP client wrapper functional

### Week 4: UI Components & Data Visualization

#### Day 22-24: Budget Components
**Goal**: 予算関連UIコンポーネント

**Tasks**:
- [ ] `TripCard.tsx` - Trip overview cards
- [ ] `BudgetCharts.tsx` - Chart.js integration  
- [ ] Bar chart: planned vs actual
- [ ] Pie chart: category breakdown
- [ ] Budget progress indicators

**Deliverable**: Budget visualization components

#### Day 25-28: Transaction Management
**Goal**: 取引管理機能

**Tasks**:
- [ ] `TransactionTable.tsx` - Sortable transaction list
- [ ] Filter and search functionality
- [ ] Transaction detail modal
- [ ] `/trip/[tripId]/transactions` page
- [ ] Pagination for large datasets

**Deliverable**: Complete trip dashboard UI

## Phase 3: AI Integration (Week 5-6)

### Week 5: Claude Chat Integration

#### Day 29-31: Chat Infrastructure  
**Goal**: Claude chatbot をフロントエンドに統合

**Tasks**:
- [ ] `ChatUI.tsx` component 作成
- [ ] Message bubble components
- [ ] Input handling and validation
- [ ] Chat state management (React context)
- [ ] `/trip/[tripId]/chat` page

**Deliverable**: Chat UI foundation

#### Day 32-35: Context Integration
**Goal**: 旅行コンテキストをClaudeに渡す

**Tasks**:
- [ ] Context building logic 実装
- [ ] Trip + Budget + Preferences → Claude prompt
- [ ] Message history management
- [ ] Claude API integration on frontend
- [ ] Streaming response handling

**Deliverable**: Contextual Claude chat working

### Week 6: AI Interaction Optimization

#### Day 36-38: Conversation Patterns
**Goal**: 自然な会話パターンの実装

**Tasks**:
- [ ] Budget-specific conversation flows
- [ ] Trip planning assistance patterns  
- [ ] Expense affordability checking
- [ ] Post-trip reflection prompts
- [ ] Conversation templates

**Deliverable**: Optimized AI interactions

#### Day 39-42: Performance & UX
**Goal**: レスポンス速度とUX向上

**Tasks**:
- [ ] Response caching strategies
- [ ] Typing indicators and loading states
- [ ] Message retry mechanism
- [ ] Error handling for API failures
- [ ] Mobile responsiveness

**Deliverable**: Production-ready chat experience

## Phase 4: Production & Polish (Week 7-8)

### Week 7: Testing & Integration

#### Day 43-45: End-to-End Testing
**Goal**: 完全なワークフローテスト

**Tasks**:
- [ ] Gmail extraction → Budget calculation → Frontend display
- [ ] Multi-trip scenarios testing
- [ ] Currency conversion accuracy testing
- [ ] Performance testing with realistic data volumes
- [ ] Cross-browser compatibility testing

**Deliverable**: Fully tested system

#### Day 46-49: Error Handling & Monitoring
**Goal**: プロダクション品質のエラー処理

**Tasks**:
- [ ] Comprehensive error boundaries
- [ ] Graceful degradation strategies
- [ ] Monitoring and alerting setup
- [ ] Retry mechanisms for external APIs
- [ ] Fallback modes for service failures

**Deliverable**: Production-ready error handling

### Week 8: Documentation & Deployment

#### Day 50-52: Documentation
**Goal**: ユーザーおよび開発者向けドキュメント

**Tasks**:
- [ ] User guide for travel companion features
- [ ] Setup instructions for all components
- [ ] API documentation for MCP tools
- [ ] Troubleshooting guide
- [ ] Architecture overview document

**Deliverable**: Complete documentation

#### Day 53-56: Deployment & Launch
**Goal**: プロダクション環境へのデプロイ

**Tasks**:
- [ ] Production environment configuration
- [ ] Next.js deployment (Vercel)
- [ ] MCP server hosting setup
- [ ] Environment variable management
- [ ] Launch checklist and rollback plans

**Deliverable**: Live production system

## Technical Architecture

### Project Structure
```
universal-memory/
├── scripts/
│   ├── extract_transactions_from_gmail.py
│   ├── extract_transactions_from_limitless.py
│   └── update_trip_budget.py
└── data/
    └── memory/
        └── structured/
            ├── travel/trips/{trip-id}/
            │   ├── trip.yaml
            │   └── budget.yaml
            └── finance/transactions/
                └── {transaction-id}.yaml

universal-memory-mcp/             # TypeScript MCP Server
├── src/
│   └── tools/
│       └── budget-tools.ts
└── package.json

travel-companion-ui/              # Next.js Frontend
├── pages/
├── components/
├── lib/
│   └── mcpClient.ts
└── package.json
```

### Technology Stack

**Backend**:
- Python 3.11 for extraction scripts
- TypeScript/Node.js for MCP server
- YAML files for data storage

**Frontend**:  
- Next.js 14 with TypeScript
- Tailwind CSS for styling
- Chart.js for data visualization
- React Context for state management

**AI Integration**:
- Claude API for transaction extraction
- Claude API for chat interactions
- MCP protocol for tool integration

## Success Metrics

### Phase 1 (Backend) Success Criteria:
- [ ] Extract transactions from 10+ Gmail receipts with >80% accuracy
- [ ] Extract spending events from 5+ LimitlessAI transcripts
- [ ] Calculate budget for sample trip with 100% accuracy
- [ ] MCP tools respond within 2 seconds

### Phase 2 (Frontend) Success Criteria:
- [ ] All trip pages render correctly
- [ ] Budget charts display accurate data
- [ ] Transaction filtering and pagination working
- [ ] Mobile-responsive design

### Phase 3 (AI) Success Criteria:
- [ ] Claude chat provides contextual responses
- [ ] Budget questions answered accurately
- [ ] Conversation flows feel natural
- [ ] Response times under 5 seconds

### Phase 4 (Production) Success Criteria:
- [ ] 99% uptime for all components
- [ ] Handle 100+ trips without performance issues
- [ ] Complete user documentation
- [ ] Zero critical bugs in production

## Risk Mitigation

### High Risk Items:
1. **Claude API costs** - Implement prompt optimization and caching
2. **Frontend-MCP integration complexity** - Extensive testing and fallbacks
3. **Data consistency across components** - Validation at all boundaries
4. **Performance with large datasets** - Pagination and lazy loading

### Contingency Plans:
1. **Claude API failure** - Local fallback for basic categorization
2. **MCP server issues** - Direct file system access mode
3. **Frontend deployment problems** - Local development mode documentation
4. **Budget calculation errors** - Manual correction tools

This comprehensive plan delivers a full-stack travel companion system that transforms Universal Memory into an intelligent, budget-aware travel assistant.