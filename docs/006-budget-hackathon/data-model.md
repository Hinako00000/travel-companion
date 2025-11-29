# Data Model: Universal Memory Travel Companion System

**Feature**: 006-budget-hackathon  
**Purpose**: Define data structures, schemas, and relationships for full-stack travel companion system with budget management

## Overview

本システムは Universal Memory の structured フォルダ構造を拡張し、Finance層を追加する。旅行関連のデータは既存の `structured/travel/` 配下に、金融データは新しい `structured/finance/` 配下に格納される。

## Core Entities

### 1. Trip Profile

旅行の基本情報、目標、制約、仲間などを含む包括的な旅行プロファイル。

**Attributes**:
- `trip_id` (string): 旅行の一意識別子 (e.g., "2025-kyoto-friends")
- `destination` (string): 主要な目的地 (e.g., "Kyoto")
- `dates` (object): 旅行期間
  - `start` (date): 開始日 (e.g., "2025-03-10")
  - `end` (date): 終了日 (e.g., "2025-03-14")
- `companions` (list): 同行者リスト (e.g., ["friend_A", "friend_B"])
- `goals` (list): 旅行の目標・やりたいこと (e.g., ["美味しい和食を楽しむ", "歴史的な場所に行く"])
- `constraints` (list): 制約条件 (e.g., ["予算: medium"])
- `preferences_snapshot_ref` (string): 嗜好設定への参照 (e.g., "../preferences/content.md")

**Storage Location**: `structured/travel/trips/{trip-id}/trip.yaml`

**Example**:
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

### 2. Transaction (Finance)

Gmail、LimitlessAI、または手動入力から抽出された個別の金融取引。

**Attributes**:
- `transaction_id` (string): トランザクション識別子 (e.g., "tx-2025-03-10-ana-flight")
- `date` (date): 取引日 (e.g., "2025-03-10")
- `amount` (number): 金額 (e.g., 42000)
- `currency` (string): 通貨コード (e.g., "JPY")
- `merchant` (string): 商店名 (e.g., "ANA")
- `category` (enum): カテゴリ - `flight`, `hotel`, `food`, `activities`, `shopping`, `transport`, `other`
- `method` (enum): 支払方法 - `credit_card`, `cash`, `mobile_payment`, `other`
- `trip_id` (string): 関連旅行ID (e.g., "2025-kyoto-friends")
- `source` (enum): データソース - `gmail`, `limitlessai`, `manual`
- `note` (string): メモ (e.g., "京都行き往復フライト予約")
- `raw_refs` (list): 元データへの参照

**Storage Location**: `structured/finance/transactions/{tx-id}.yaml`

**Example**:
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

### 3. Trip Budget

旅行の予算サマリー。計画予算と実際の支出から計算される。

**Attributes**:
- `trip_id` (string): 旅行識別子 (e.g., "2025-kyoto-friends")
- `currency` (string): 主要通貨 (e.g., "JPY")
- `planned` (object): 計画予算
  - `total` (number): 総計画予算
  - `by_category` (object): カテゴリ別予算
- `actual` (object): 実際の支出
  - `total` (number): 総支出額
  - `by_category` (object): カテゴリ別支出
- `remaining` (object): 残予算
  - `total` (number): 総残予算
  - `by_category` (object): カテゴリ別残予算

**Storage Location**: `structured/travel/trips/{trip-id}/budget.yaml`

**Example**:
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

## Entity Relationships

```
Trip Profile (1) ──< Transaction (N) [via trip_id]
Trip Profile (1) ──< Trip Budget (1) [calculated from transactions]
Transaction (N) ──> Source Data (1) [via raw_refs]
```

## File System Structure

```
structured/
├── travel/
│   ├── trips/
│   │   └── {trip-id}/
│   │       ├── trip.yaml                # Trip profile
│   │       ├── budget.yaml              # Calculated budget summary
│   │       ├── summary.md               # Trip summary (existing)
│   │       ├── learnings.md             # Trip learnings (existing)
│   │       └── highlights.md            # Trip highlights (existing)
│   └── preferences/
│       └── content.md                   # Travel preferences (existing)
└── finance/
    └── transactions/
        └── {transaction-id}.yaml       # Individual transactions

config/
└── exchange_rates.yaml                 # Currency conversion rates

scripts/
├── extract_transactions_from_gmail.py
├── extract_transactions_from_limitless.py
└── update_trip_budget.py
```

## Data Processing Pipeline

### Transaction Association Logic
1. **Explicit trip_id** - Transaction explicitly references a trip
2. **Date range matching** - Transaction date falls within trip dates  
3. **Location matching** - Merchant location matches trip destinations
4. **Manual assignment** - CLI tools for manual association

### Budget Calculation Flow
1. **Load planned budget** from `trip.yaml`
2. **Aggregate transactions** by category for the trip
3. **Convert currencies** using fixed exchange rates
4. **Calculate remaining** budget (planned - actual)
5. **Write budget.yaml** with updated totals

### Category Mapping

**Travel-specific categories**:
- `flight` - 航空券、飛行機代
- `hotel` - 宿泊費、ホテル代  
- `food` - 食事、レストラン、カフェ
- `activities` - アクティビティ、観光、体験
- `shopping` - ショッピング、お土産
- `transport` - 現地交通費、電車、タクシー
- `other` - その他の支出

## Implementation Notes

### Currency Handling
- 主要通貨は旅行の `trip.yaml` で定義
- 固定レートでの通貨変換（MVP用）
- 将来的にはリアルタイムレート取得を検討

### Data Quality
- AI抽出には信頼度スコア付与
- 低信頼度取引は手動レビュー対象
- 重複検出とマージ機能

### Performance Considerations  
- 取引データはトリップ単位でパーティション
- 大量取引の場合は月別サブディレクトリ
- 予算計算結果のキャッシュ

このデータモデルは既存のUniversal Memory構造との互換性を保ちながら、予算管理機能の堅牢な基盤を提供する。