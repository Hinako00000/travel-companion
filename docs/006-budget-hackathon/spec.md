# Feature Specification: Universal Memory Travel Companion System

**Feature Branch**: `006-budget-hackathon`
**Created**: 2025-11-29
**Updated**: 2025-11-29
**Status**: Backend Implementation Complete
**Input**: Contextual AI travel companion with seamless question answering + budget management features

## 1. Overview

Universal Memory Travel Companion は、**コンテキスト不要で質問に答える旅行AI**をメイン機能とし、予算管理を補助機能とする統合システム。

### 🎯 核心価値提案

**🎤 音声で話しかけるだけ：「今ぼったくりタクシーかな？」「お腹空いた」「コーヒー飲みたい」**
↓
**🤖 AIが音声で即座に回答：毎回コンテキストを説明することなく、個人に最適化された的確な回答**

### 🧠 システムの中核機能

**1. 🎤 音声対話AI（メイン機能）**
- **音声で質問**: OpenAI Whisper による高精度音声認識（日本語・英語）
- **コンテキスト自動統合**: ユーザープロファイル + 現在地情報 + 旅行状況 + 支出履歴
- **AI回答生成**: OpenAI GPT-4o-mini による状況認識回答
- **音声で回答**: OpenAI TTS による自然な音声合成（6種類の声）
- **完全ハンズフリー**: 毎回コンテキストを説明する必要なし

**2. Universal Memory統合（基盤機能）**
- **Gmail データ統合**: 領収書・請求書メールからの支出自動抽出
- **LimitlessAI データ統合**: 会話履歴からの個人コンテキスト・支出情報抽出
- 個人の嗜好・行動パターン分析
- 旅行関連イベント自動識別

**3. 予算管理システム（補助機能）**
- リアルタイム支出追跡
- カテゴリ別予算分析
- Gmail/LimitlessAI自動取引抽出

### システム構成

```
Universal Memory (既存データ統合)
          ↓
Context Assembly Engine ←→ Claude API
          ↓
Question: "今ぼったくりタクシーかな？"
          ↓
Answer: "東京の標準料金は¥320基本料金+¥80/280mです。
         あなたの現在位置から考えると、妥当な金額のようです。"
```

**主要コンポーネント**:
- **Context Assembly Engine** - 全コンテキスト自動統合
- **User Profile Manager** - 個人データ管理  
- **Location Context Provider** - 現在地情報提供
- **Trip Context Manager** - 旅行状況管理
- **Voice Interaction Engine** - 音声対話処理（Whisper + TTS）
- **Gmail Data Processor** - Gmail領収書・請求書分析
- **LimitlessAI Data Processor** - 会話履歴分析
- **Budget Calculator** - 予算計算（補助機能）
- 取引一覧
- AIチャット（Claude / ChatGPT）

本SPECは バックエンド（MCP + UM Budget Layer）とフロントエンド（UI）両方 を定義する。

## 2. System Architecture

```
                 +-------------------------------------+
                 |  Universal Memory (Existing)         |
                 |  ingest → semi-structured → structured |
                 +-----------------------+--------------+
                                         |
                                         | Read-only filesystem
                                         v
+--------------------------+    +-------------------------------+
| Next.js UI               |    |  MCP Server ("universal-memory-mcp") |
|  - Trips List            |←→ |  - um_list_trips                |
|  - Trip Dashboard        |    |  - um_get_trip_context          |
|  - Budget Visualizer     |    |  - um_get_trip_budget           |
|  - Transactions Table    |    |  - um_get_preferences           |
|  - Chat with AI          |    |  - (optional) search            |
+-------------+------------+    +-------------------------------+
              |                                   ^
              v                                   |
        +-----+-----------------------------+     |
        | Budget Memory Layer               |     |
        |  - Gmail transaction extraction   |     |
        |  - Limitless transaction infer    |     |
        |  - update_trip_budget aggregator  |-----+
        |  - write to structured/finance    |
        +-----------------------------------+
```

### Key Components
- **scripts/extract_transactions_from_gmail.py** - Gmail receipt extraction
- **scripts/extract_transactions_from_limitless.py** - LimitlessAI transcript processing  
- **scripts/update_trip_budget.py** - Budget aggregation and calculation
- **universal-memory-mcp** - TypeScript MCP server with UM integration
- **travel-companion-ui** - Next.js frontend application

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Context-Free AI Questioning (Priority: P1)

A traveler can ask any travel-related question without providing context, and the AI responds with personalized, location-aware answers based on their profile, current location, and trip details.

**Why this priority**: Core value proposition - eliminates friction of context explanation for instant travel assistance.

**Independent Test**: Can be tested with sample user profiles, location data, and questions.

**Acceptance Scenarios**:

1. **Given** user asks "今ぼったくりタクシーかな？", **When** AI processes question, **Then** system provides taxi rate comparison based on current location without asking for details
2. **Given** user says "お腹空いた", **When** AI responds, **Then** system suggests restaurants matching user preferences and current location context
3. **Given** user asks "予算大丈夫？", **When** AI analyzes, **Then** system provides trip budget status without needing to specify which trip

### User Story 2 - Automatic Context Assembly (Priority: P1)

The system automatically gathers user profile, location context, and trip information to provide comprehensive context for AI responses without manual input.

**Why this priority**: Context assembly automation is essential for seamless user experience.

**Independent Test**: Can be tested with mock user data and location information.

**Acceptance Scenarios**:

1. **Given** user profile exists, **When** question is asked, **Then** system automatically includes food preferences, travel style, and constraints
2. **Given** current location is detected, **When** response is generated, **Then** system includes local prices, culture tips, and safety information
3. **Given** active trip exists, **When** travel question is posed, **Then** system includes trip context, budget status, and destination information

### User Story 3 - Intelligent Budget Tracking (Priority: P2)

The system tracks expenses and provides budget insights as a supplementary feature to enhance travel decision-making, integrated with the contextual AI responses.

**Why this priority**: Budget awareness supports better travel decisions within the AI conversation flow.

**Independent Test**: Can be tested with sample trips and transaction data.

**Acceptance Scenarios**:

1. **Given** trip has budget configuration, **When** user asks about spending, **Then** AI includes budget status in contextual response
2. **Given** transactions are processed, **When** budget question is asked, **Then** system provides real-time spending analysis by category
3. **Given** budget threshold is approached, **When** relevant questions are asked, **Then** AI proactively mentions budget considerations

## 3. Data Model

本システムは Universal Memory の structured フォルダ構造を拡張し、Finance層を追加する。

### 3.1 Trip Profile (trip.yaml)

**保存場所**: `structured/travel/trips/<trip-id>/trip.yaml`

```yaml
trip_id: 2025-kyoto-friends
destination: Kyoto
dates:
  start: 2025-03-10
  end: 2025-03-14
companions:
  - friend_A
  - friend_B
goals:
  - 美味しい和食を楽しむ
  - 歴史的な場所に行く
constraints:
  - 予算: medium
preferences_snapshot_ref: ../preferences/content.md
```

### 3.2 Transaction Model (Finance)

**保存場所**: `structured/finance/transactions/<tx-id>.yaml`

```yaml
transaction_id: tx-2025-03-10-ana-flight
date: 2025-03-10
amount: 42000
currency: JPY
merchant: ANA
category: flight
method: credit_card
trip_id: 2025-kyoto-friends
source: gmail
note: "京都行き往復フライト予約"
raw_refs:
  - structured/gmail/ana-flight-2025-03-10.md
```

**カテゴリ例**:
- `flight`
- `hotel` 
- `food`
- `activities`
- `shopping`
- `transport`
- `other`

### 3.3 Trip Budget (budget.yaml)

**生成場所**: `structured/travel/trips/<trip-id>/budget.yaml`

```yaml
trip_id: 2025-kyoto-friends
currency: JPY

planned:
  total: 120000
  by_category:
    flight: 40000
    hotel: 40000
    food: 25000
    activities: 15000

actual:
  total: 83500
  by_category:
    flight: 42000
    hotel: 30000
    food: 9500
    activities: 2000

remaining:
  total: 36500
  by_category:
    flight: -2000
    hotel: 10000
    food: 15500
    activities: 13000
```

## 4. Budget Memory Layer (Backend)

Universal Memory は データ構造を統一整理するが、予算計算は 追加スクリプトで行う。

### 4.1 Gmail → Transactions

**Script**: `scripts/extract_transactions_from_gmail.py`

**動作**:
1. `structured/gmail/**` を走査
2. `content.md` を Claude に渡す
3. トランザクションを抽出
4. YAMLとして `structured/finance/transactions/**` に書き出す

**Claudeプロンプト**:
```
You are analyzing an email receipt.
Extract all spending transactions as JSON only.
Fields: transaction_id, date, amount, currency, merchant, category, method, note.
```

### 4.2 LimitlessAI → Transactions

**Script**: `scripts/extract_transactions_from_limitless.py`

**動作**:
1. Limitlessの会話ログに金額や支払いが出たらトランザクションとして記録する

**Claudeプロンプト**:
```
You are analyzing a conversation transcript.
Identify any spending events (e.g., "1500円でカフェ行った").
Output JSON with approximate transactions.
```

### 4.3 Aggregator: Trip Budget Generator

**Script**: `scripts/update_trip_budget.py`

**動作**:
1. すべての trips をロード
2. すべての transactions をロード  
3. 日付・trip_id推論でマッピング
4. planned vs actual vs remaining を計算
5. `budget.yaml` を更新

## 5. MCP Server Spec (universal-memory-mcp)

MCPサーバーは Universal Memory をラップし、コンテキスト統合とAI支援機能を提供する。

### 5.1 Core Contextual Tools

#### 1. um_answer_contextual_question(question, trip_id?)
- **purpose**: コンテキスト不要の質問応答（メイン機能）
- **input**: 
```json
{
  "question": "今ぼったくりタクシーかな？",
  "trip_id": "optional"
}
```
- **output**: 完全なコンテキストを含むClaude回答

#### 2. um_get_user_context()
- **purpose**: ユーザープロファイル自動取得
- **output**:
```json
{
  "profile": {
    "name": "Yuki Handa",
    "preferences": {"food": ["Japanese", "Italian"], ...},
    "constraints": {...}
  },
  "travel_history": {...},
  "spending_patterns": {...}
}
```

#### 3. um_get_location_context(location?)
- **purpose**: 現在地情報・ローカル価格取得
- **output**:
```json
{
  "current_location": {"city": "Tokyo", ...},
  "local_info": {"currency": "JPY", "tipping": "none", ...},
  "travel_context": {
    "transport": {"taxi_rate": "¥320 base + ¥80/280m", ...},
    "safety": {"general": "very safe", ...}
  }
}
```

### 5.2 Trip Management Tools

#### 4. um_list_trips()
- **purpose**: 利用可能な trip をリスト化
- **output**: 旅行リスト + 予算サマリー

#### 5. um_get_trip_context(trip_id)
- **purpose**: 包括的旅行コンテキスト取得
- **output**: 旅行詳細 + 設定 + 最近の取引

#### 6. um_get_trip_budget(trip_id)
- **purpose**: リアルタイム予算計算
- **output**: 予算 vs 実績分析、カテゴリ別内訳

### 5.3 Universal Memory Data Integration Tools

#### 7. um_get_gmail_data(query?, limit?, date_range?)
- **purpose**: Gmail データ取得・支出抽出
- **input**: 検索クエリ、件数制限、期間フィルタ
- **output**: メール一覧 + 領収書検出 + 支出金額抽出

#### 8. um_get_limitless_data(query?, limit?, date_range?)
- **purpose**: LimitlessAI会話データ取得・コンテキスト抽出
- **input**: 検索クエリ、件数制限、期間フィルタ  
- **output**: 会話履歴 + 個人嗜好 + 支出情報

#### 9. um_extract_travel_events(trip_id?, event_types?)
- **purpose**: Gmail + LimitlessAI から旅行関連イベント統合抽出
- **input**: 旅行ID（任意）、イベントタイプフィルタ
- **output**: 予約・支出・活動イベント + 総支出額サマリー

### 5.4 Voice Interaction Tools

#### 10. um_voice_question(audio_base64, trip_id?, voice_preference?)
- **purpose**: 音声質問→音声回答（メイン機能）
- **input**: Base64音声データ、旅行コンテキスト、音声設定
- **output**: 音声回答 + テキスト + コンテキスト情報

#### 11. um_speech_to_text(audio_base64, language?)
- **purpose**: 音声をテキストに変換
- **input**: Base64音声データ、言語設定
- **output**: 認識テキスト + 信頼度

#### 12. um_text_to_speech(text, voice?)
- **purpose**: テキストを音声に変換  
- **input**: テキスト、音声タイプ
- **output**: Base64音声データ

### 5.5 Currency Exchange Tools

#### 13. um_get_exchange_rates(base_currency?)
- **purpose**: リアルタイム為替レート取得
- **input**: 基準通貨（デフォルト：JPY）
- **output**: 為替レート一覧 + 更新日時

#### 14. um_convert_currency(amount, from_currency, to_currency?)
- **purpose**: 通貨換算（リアルタイムレート使用）
- **input**: 金額、元通貨、目標通貨（デフォルト：JPY）
- **output**: 換算結果 + 為替レート + 換算日時

#### 15. um_get_spending_with_conversion(trip_id?, target_currency?)
- **purpose**: 支出サマリー（全て目標通貨に換算）
- **input**: 旅行ID（任意）、目標通貨（デフォルト：JPY）
- **output**: 通貨別支出内訳 + 総合計（目標通貨）

### 5.6 Implementation Notes
- TypeScript / Node.js
- MCP Server uses @modelcontextprotocol/sdk
- File I/O only
- No mutation
- Use YAML parser
- Environment variable: UM_DATA_ROOT 指定必須

## 6. Next.js UI Specification

### 6.1 Page Structure
- `/` → Trips List
- `/trip/[tripId]` → Trip Dashboard  
- `/trip/[tripId]/budget` → Budget Visualization
- `/trip/[tripId]/transactions` → Transactions List
- `/trip/[tripId]/chat` → AI Chat

### 6.2 Components

#### TripCard.tsx
- destination
- dates  
- remaining budget

#### BudgetCharts.tsx
- Bar chart: planned vs actual
- Pie chart: category breakdown

#### TransactionTable.tsx
- Tabular list of transactions

#### ChatUI.tsx
- Left: user/assistant bubbles
- Bottom: input box
- Every message → MCPリクエスト → Claude呼び出し

### 6.3 MCP Client Wrapper（lib/mcpClient.ts）
```typescript
export async function listTrips() {}
export async function getTripContext(trip_id) {}
export async function getTripBudget(trip_id) {}
export async function getPreferences() {}
```

## 7. AI Interaction Model

### 7.1 コンテキスト自動統合

ユーザーが質問する度に、システムが自動的に以下のコンテキストを統合：

```json
{
  "user": {
    "profile": "ユーザープロファイル（好み、制約、履歴）",
    "spending_patterns": "支出パターン分析"
  },
  "location": {
    "current_location": "現在地情報",
    "local_prices": "現地価格情報", 
    "culture_tips": "文化・マナー情報",
    "safety_info": "安全情報"
  },
  "trip": {
    "current_trip": "現在の旅行詳細",
    "budget_status": "予算状況",
    "recent_transactions": "最近の支出"
  },
  "question": "ユーザーの質問"
}
```

### 7.2 AI応答パターン例

**質問**: 「今ぼったくりタクシーかな？」

**自動コンテキスト**:
- 現在地: 東京
- 標準料金: ¥320基本+¥80/280m
- ユーザー予算状況: 交通費¥60,000中¥0使用

**AI回答**:
「東京のタクシー標準料金は¥320基本料金+¥80/280mです。あなたの旅行予算では交通費にまだ余裕がありますが、長距離の場合は電車のほうがお得です。現在の料金が標準的かどうか、メーターを確認してください。」

### 7.3 質問タイプ別対応

1. **価格・コスト関連**: 現地価格 + 予算状況を総合判断
2. **食事関連**: 好み + 現在地 + 予算を考慮した提案
3. **移動関連**: 現在地 + 目的地 + 交通手段 + 予算を統合
4. **予算関連**: 現在の支出状況 + 残日数で詳細分析

## 8. Deployment

- **Universal Memory**: local filesystem
- **MCP Server**: local Node.js
- **Next.js UI**: local dev or Vercel
- **Claude API key**: UI .env.local

## 9. Future Work

- 実行可能な "予算警告"
- GPSや地図連携
- 旅ごとに自動アルバム生成
- 自動予定調整（Calendar integration）
- 毎日の行動予測（LimitlessAI分析）

## 10. Implementation Status & Plan

### ✅ Phase 1: Backend Infrastructure (COMPLETED)
- ✅ Enhanced transaction schema (YAML)
- ✅ Trip profile data model
- ✅ User context management system
- ✅ Location context provider
- ✅ Budget calculation engine
- ✅ MCP tools for contextual AI
- ✅ Claude API integration framework

### ✅ Phase 2: Universal Memory Integration (COMPLETED)
- ✅ Gmail data extraction and spending analysis
- ✅ LimitlessAI conversation data extraction  
- ✅ Personal context and preference extraction
- ✅ Travel event identification and consolidation
- ✅ Spending summary across data sources

### ✅ Phase 3: Voice Interaction (COMPLETED)  
- ✅ OpenAI Whisper speech-to-text integration
- ✅ OpenAI TTS text-to-speech integration
- ✅ Voice conversation flow management
- ✅ Error handling for voice processing
- ✅ Multi-language support (Japanese/English)

### ✅ Phase 4: AI Integration (COMPLETED)
- ✅ Context assembly engine
- ✅ Contextual question answering framework
- ✅ OpenAI GPT API integration (using GPT-4o-mini)
- ✅ Japanese language prompting and responses
- ✅ Comprehensive context integration (user + location + spending + conversations)
- ✅ Fallback system with enhanced mock responses
- ✅ Production-ready AI response testing

### ✅ Phase 5: Currency Exchange Integration (COMPLETED)
- ✅ Real-time exchange rate API integration
- ✅ Multi-currency support (JPY, USD, EUR, GBP, CNY, KRW)
- ✅ Automatic currency conversion for spending analysis
- ✅ Fallback exchange rates for offline operation
- ✅ Currency conversion tools and MCP endpoints

### ✅ Phase 6: Interactive Demo System (COMPLETED)
- ✅ Comprehensive interactive demo (`interactive_demo.py`)
- ✅ Voice interaction demo (`voice_demo.py`)
- ✅ Quick system validation (`quick_test.py`)
- ✅ All feature testing and validation
- ✅ User-friendly command-line interface

### ✅ Phase 7: Frontend Development (COMPLETED)
- ✅ Voice-first UI design
- ✅ Real-time context display
- ✅ Trip management interface
- ✅ Budget visualization (secondary)
- ✅ Audio recording/playback controls
- ✅ Next.js 14 + TypeScript implementation
- ✅ Mobile-responsive design
- ✅ Timeline and suggestion components

### 🚀 Phase 8: Production Ready System (COMPLETED)
- ✅ Complete end-to-end voice interaction system
- ✅ MCP server integration with voice tools
- ✅ Frontend-backend voice communication
- ✅ Production-ready demo and testing scripts
- ✅ Comprehensive documentation and setup guides

### ⏳ Phase 9: Production Deployment (PENDING)
- MCP server deployment to production
- Frontend hosting and CDN setup
- Performance monitoring and optimization
- User authentication and multi-user support

### Current Implementation Files:
```
apps/travel-companion/
├── README.md                         # Project overview and usage guide
├── backend/                          # Backend implementation
│   ├── mcp-server/                   # MCP server tools
│   │   ├── enhanced_tools.py         # Core MCP tools + Gmail/LimitlessAI + Currency
│   │   ├── voice_tools.py           # Voice interaction tools  
│   │   └── hackathon_tools.py       # Original hackathon tools
│   ├── ai/                          # AI integration modules
│   │   ├── claude_client.py         # Claude API client  
│   │   └── openai_voice_client.py   # OpenAI Whisper + TTS integration
│   └── scripts/                     # Data processing scripts
│       ├── extract_transactions_from_gmail.py
│       └── extract_transactions_from_limitless.py
├── demos/                           # Demo and test scripts
│   ├── interactive_demo.py          # Main interactive demo (all features)
│   ├── voice_demo.py               # Voice interaction testing
│   ├── quick_test.py               # System validation and setup check
│   ├── test_backend_implementation.py # Backend tests
│   └── demo_backend.py             # Live backend demo
├── frontend/                        # Next.js frontend (voice-first UI)
│   └── ...                         # React components, pages, etc.
└── docs/006-budget-hackathon/       # Technical specifications
    ├── spec.md                     # Main specification (this file)
    ├── plan.md                     # Implementation plan
    └── ...                         # Additional docs

data/memory/structured/              # Universal Memory data structure
├── travel/trips/trip_tokyo_001.yaml # Sample trip data
├── finance/transactions/tx_*.yaml   # Enhanced transaction records
├── gmail/                          # Gmail data (Universal Memory)
└── limitless/                      # LimitlessAI data (Universal Memory)
```

**Project Structure**:
```
specs/006-budget-hackathon/
├── spec.md                     # Main specification
├── plan.md                     # Implementation plan
├── data-model.md               # Data structures
├── ui-specification.md         # Frontend details
├── mcp-server-spec.md          # MCP server details
├── ai-interaction-model.md     # Claude integration
└── contracts/                  # Schema definitions

scripts/
├── extract_transactions_from_gmail.py
├── extract_transactions_from_limitless.py
└── update_trip_budget.py

universal-memory-mcp/           # TypeScript MCP Server
└── src/tools/budget-tools.ts

travel-companion-ui/            # Next.js Frontend
├── pages/
├── components/
└── lib/mcpClient.ts
```