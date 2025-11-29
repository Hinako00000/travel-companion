# Universal Memory Travel Companion

**🎤 音声で話すだけで、個人に最適化された旅行アドバイスをAIが音声で回答**

Travel Companionは、Universal Memoryの個人データを活用し、**音声対話をメインとした**次世代旅行AIシステムです。「今ぼったくりタクシーかな？」と話しかけるだけで、AIがあなたの状況を理解して音声で的確にアドバイスします。

## 🎯 主な機能

### 🎤 音声対話AI（メイン機能）
- **🗣️ 音声で質問**: 「今ぼったくりタクシーかな？」「お腹空いた」と話しかけるだけ
- **🤖 音声で回答**: AIが個人の状況を理解して音声で的確にアドバイス
- **🌐 多言語対応**: 日本語・英語の自動識別
- **🎵 自然な音声**: OpenAI TTS による6種類の音声選択
- **⚡ 完全ハンズフリー**: 毎回コンテキストを説明する必要なし

### 🧠 コンテキスト自動統合
- **現在地の料金情報** + **ユーザーの支出履歴** + **個人の好み** を自動統合
- **OpenAI GPT-4o-mini** による状況認識AI
- **Universal Memory統合**: Gmail・LimitlessAIから自動データ抽出

### 🌍 データ統合（バックグラウンド）
- **Gmail**: 領収書自動抽出、多通貨対応、店舗名認識  
- **LimitlessAI**: 会話から支出情報・個人嗜好抽出
- **為替レート**: リアルタイムレート取得、自動通貨換算

### 💱 為替レート機能
- **リアルタイム為替レート取得** (JPY, USD, EUR, GBP, CNY, KRW)
- **自動通貨変換**: 全ての支出を任意の通貨に統一
- **フォールバック機能**: オフライン時も概算レート使用

## 📁 システム構成

```
apps/travel-companion/
├── README.md                    # このファイル
├── backend/                     # バックエンド実装
│   ├── mcp-server/             # MCP サーバー
│   │   ├── enhanced_tools.py   # Core MCP tools + Gmail/LimitlessAI + Currency
│   │   ├── voice_tools.py      # Voice interaction tools
│   │   └── hackathon_tools.py  # Original tools
│   ├── ai/                     # AI統合
│   │   ├── claude_client.py    # Claude API client
│   │   └── openai_voice_client.py # OpenAI Whisper + TTS
│   └── scripts/                # データ処理スクリプト
│       ├── extract_transactions_from_gmail.py
│       └── extract_transactions_from_limitless.py
├── frontend/                   # Next.js フロントエンド
│   └── ...
├── demos/                      # デモ・テストスクリプト
│   ├── interactive_demo.py     # メイン対話デモ
│   ├── voice_demo.py           # 音声機能テスト
│   ├── quick_test.py           # 簡単動作確認
│   ├── demo_backend.py         # バックエンドデモ
│   └── test_backend_implementation.py # バックエンドテスト
└── docs/                       # 仕様書
    └── 006-budget-hackathon/
        ├── spec.md             # メイン仕様書
        ├── plan.md             # 実装計画
        └── ...
```

## 🚀 クイックスタート

### 1. 環境設定
```bash
# OpenAI API キー設定
export OPENAI_API_KEY='your-api-key-here'

# 依存関係インストール
pip install openai requests anthropic
```

### 2. 動作確認
```bash
# 簡単動作確認
cd demos
python quick_test.py

# フル対話デモ
python interactive_demo.py

# 音声機能テスト
python voice_demo.py
```

### 3. 使用例

#### コンテキスト質問応答
```python
# バックエンドインポート
from backend.mcp_server.enhanced_tools import answer_contextual_question

# 質問 (コンテキスト不要)
result = answer_contextual_question("今ぼったくりタクシーかな？")
print(result['ai_response'])
# → "東京のタクシー標準料金は¥320基本料金+¥80/280mです..."
```

#### 音声対話
```python
from backend.mcp_server.voice_tools import process_voice_question

# 音声質問→音声回答
result = process_voice_question(audio_base64_data)
print("AI音声回答が生成されました")
```

#### 為替レート・支出分析
```python
from backend.mcp_server.enhanced_tools import get_spending_with_currency_conversion

# 支出を日本円に統一
result = get_spending_with_currency_conversion(target_currency="JPY")
print(f"総支出: {result['currency_summary']['total_converted']:,} JPY")
```

## 📊 実装状況

### ✅ 完了済み
- ✅ Backend Infrastructure
- ✅ Universal Memory Integration (Gmail + LimitlessAI)
- ✅ Voice Interaction (Whisper + TTS)
- ✅ AI Integration (OpenAI GPT)
- ✅ Currency Exchange Integration
- ✅ Interactive Demo System

### ⏳ 進行中
- ⏳ Frontend Development (Voice-first UI)
- ⏳ Production Deployment

## 🔧 開発・デバッグ

### MCP Tools テスト
```bash
# MCP サーバー起動
cd backend/mcp-server
python -m mcp.stdio_server

# 個別機能テスト
python demos/test_backend_implementation.py
```

### 音声機能デバッグ
```bash
# 音声要件確認
python demos/voice_demo.py
# Option 1: Check voice requirements

# 音声対話テスト
# Option 4: Test voice conversation
```

## 📚 主要MCP Tools

### コンテキスト統合
- `um_answer_contextual_question` - コンテキスト自動統合質問応答
- `um_get_user_context` - ユーザープロファイル取得
- `um_get_location_context` - 現在地情報取得

### データ統合  
- `um_get_gmail_data` - Gmail データ取得・支出抽出
- `um_get_limitless_data` - LimitlessAI会話データ取得
- `um_extract_travel_events` - 旅行関連イベント統合抽出

### 音声対話
- `um_voice_question` - 音声質問→音声回答
- `um_speech_to_text` - 音声→テキスト
- `um_text_to_speech` - テキスト→音声

### 為替レート
- `um_get_exchange_rates` - リアルタイム為替レート取得
- `um_convert_currency` - 通貨換算
- `um_get_spending_with_conversion` - 支出サマリー（通貨統一）

## 🛠️ 技術スタック

- **Backend**: Python 3.11, OpenAI API, MCP Protocol
- **AI**: OpenAI GPT-4o-mini, Whisper, TTS
- **Frontend**: Next.js 14, TypeScript, Tailwind CSS
- **Data**: YAML, Universal Memory structure
- **Currency**: Real-time exchange rates API

## 🔧 トラブルシューティング

### よくある問題

1. **OpenAI API エラー**
   ```bash
   export OPENAI_API_KEY='your-api-key-here'
   ```

2. **データが見つからない**
   - Universal Memory の `data/memory/structured/` にGmail・LimitlessAIデータを配置

3. **音声機能が無効**
   ```bash
   pip install openai
   ```

4. **為替レート取得失敗**
   - インターネット接続を確認（フォールバックレート使用）

## 📈 次のステップ

1. **フロントエンド開発**: 音声ファーストUI
2. **プロダクションデプロイ**: MCPサーバーのデプロイ
3. **機能拡張**: 新しい旅行機能の追加

## 📚 詳細仕様

詳細な技術仕様は `docs/006-budget-hackathon/spec.md` を参照。

---

**Universal Memory Travel Companion** - 次世代音声対話旅行AI