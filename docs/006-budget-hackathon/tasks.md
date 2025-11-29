# Tasks: Budget Management Implementation

**Feature**: 006-budget-hackathon
**Timeline**: 4 weeks (28 days)
**Status**: Planning

## Week 1: Core Infrastructure

### Day 1 - Project Setup and Data Models
- [ ] Create `src/budget/` module structure
- [ ] Implement `Transaction` dataclass in `src/budget/models/transaction.py`
- [ ] Implement `Budget` dataclass in `src/budget/models/budget.py`
- [ ] Create YAML serialization utilities
- [ ] Write unit tests for data models
- [ ] Set up project dependencies (anthropic, pyyaml, pydantic)

**Deliverable**: Core data models with serialization and validation

### Day 2 - File System Utilities
- [ ] Create `src/budget/utils/file_utils.py` for transaction file operations
- [ ] Implement transaction ID generation logic
- [ ] Create directory structure utilities
- [ ] Implement atomic file write operations
- [ ] Add file system validation and error handling
- [ ] Write integration tests for file operations

**Deliverable**: Robust file system abstraction layer

### Day 3 - Gmail Extractor Foundation
- [ ] Create `src/budget/extractors/base_extractor.py` interface
- [ ] Start `src/budget/extractors/gmail_extractor.py`
- [ ] Implement email receipt detection heuristics
- [ ] Integrate with existing `src/ingest/connectors/gmail_connector.py`
- [ ] Create sample receipt email fixtures for testing
- [ ] Write unit tests for receipt detection

**Deliverable**: Gmail receipt identification working

### Day 4 - Claude Integration for Gmail
- [ ] Implement Claude API client in `src/budget/utils/claude_client.py`
- [ ] Create transaction extraction prompts
- [ ] Add error handling and retry logic for Claude API
- [ ] Implement confidence scoring for extractions
- [ ] Test with various receipt formats (English/Japanese)
- [ ] Add rate limiting and cost tracking

**Deliverable**: Gmail receipt extraction with Claude API

### Day 5 - LimitlessAI Extractor Foundation
- [ ] Create `src/budget/extractors/limitless_extractor.py`
- [ ] Implement spending event detection with regex patterns
- [ ] Integrate with existing `src/ingest/connectors/limitlessai_connector.py`
- [ ] Create sample transcript fixtures for testing
- [ ] Write unit tests for spending detection
- [ ] Test with various transcript formats

**Deliverable**: LimitlessAI spending event detection

### Day 6 - LimitlessAI Context Processing
- [ ] Implement context extraction around spending events
- [ ] Add Claude API integration for category inference
- [ ] Create location-based trip association logic
- [ ] Add merchant name extraction from context
- [ ] Write integration tests with sample transcripts
- [ ] Optimize performance for long transcripts

**Deliverable**: LimitlessAI transaction extraction complete

### Day 7 - Week 1 Integration and Testing
- [ ] Integration testing across Gmail and LimitlessAI extractors
- [ ] End-to-end testing with sample data
- [ ] Performance testing and optimization
- [ ] Code review and refactoring
- [ ] Documentation updates
- [ ] Demo preparation for Week 1 milestone

**Deliverable**: Working transaction extraction from both sources

## Week 2: Budget Calculation and CLI

### Day 8 - Trip Association Logic
- [ ] Create `src/budget/utils/trip_matcher.py`
- [ ] Implement date range matching algorithm
- [ ] Add location-based matching (merchant vs destinations)
- [ ] Create confidence scoring for associations
- [ ] Add manual override capabilities
- [ ] Write comprehensive tests for edge cases

**Deliverable**: Smart trip association for transactions

### Day 9 - Currency Conversion
- [ ] Create `src/budget/utils/currency_utils.py`
- [ ] Implement fixed exchange rate system
- [ ] Add `config/exchange_rates.yaml` management
- [ ] Create currency validation and conversion functions
- [ ] Add support for rate updates
- [ ] Write tests for conversion accuracy

**Deliverable**: Multi-currency support with fixed rates

### Day 10 - Budget Calculator Core
- [ ] Create `src/budget/aggregators/budget_calculator.py`
- [ ] Implement transaction aggregation by category
- [ ] Add planned vs actual vs remaining calculation
- [ ] Create idempotent update logic
- [ ] Add validation for mathematical consistency
- [ ] Write performance tests for large transaction sets

**Deliverable**: Budget calculation engine working

### Day 11 - Budget Calculator Advanced Features
- [ ] Add confidence filtering for transactions
- [ ] Implement duplicate detection across sources
- [ ] Create metadata tracking for calculations
- [ ] Add support for partial calculations (date ranges)
- [ ] Optimize performance for incremental updates
- [ ] Write integration tests with mixed data sources

**Deliverable**: Production-ready budget calculator

### Day 12 - CLI Interface Foundation
- [ ] Create `src/budget/cli.py` with Click framework
- [ ] Implement `extract-gmail` command
- [ ] Implement `extract-limitless` command
- [ ] Add `update-budget` command
- [ ] Create configuration management for CLI
- [ ] Write CLI integration tests

**Deliverable**: Basic CLI commands working

### Day 13 - CLI Advanced Features
- [ ] Add `add-transaction` command for manual entry
- [ ] Implement `show-budget <trip-id>` command
- [ ] Create `review-transactions <trip-id>` command
- [ ] Add `list-trips` with budget summaries
- [ ] Implement interactive transaction review workflow
- [ ] Add colored output and progress bars

**Deliverable**: Complete CLI interface

### Day 14 - Week 2 Integration and Testing
- [ ] End-to-end testing of extraction → calculation → display workflow
- [ ] Performance testing with realistic data volumes
- [ ] Error handling and edge case testing
- [ ] CLI usability testing
- [ ] Documentation updates
- [ ] Demo preparation for Week 2 milestone

**Deliverable**: Complete CLI workflow working

## Week 3: MCP Integration

### Day 15 - MCP Data Source Foundation
- [ ] Create `src/mcp/datasources/budget_datasource.py`
- [ ] Implement base MCP tool interface
- [ ] Add budget data loading and caching
- [ ] Create error handling for missing data
- [ ] Integrate with existing MCP server architecture
- [ ] Write unit tests for data source

**Deliverable**: MCP budget data source foundation

### Day 16 - um_get_trip_budget Implementation
- [ ] Implement full `um_get_trip_budget` tool
- [ ] Add input validation and schema checking
- [ ] Implement response formatting and optimization
- [ ] Add contextual statistics (burn rate, days remaining)
- [ ] Create currency conversion for responses
- [ ] Write comprehensive tool tests

**Deliverable**: `um_get_trip_budget` MCP tool complete

### Day 17 - um_list_trip_transactions Implementation
- [ ] Implement `um_list_trip_transactions` tool
- [ ] Add filtering capabilities (category, date, amount)
- [ ] Implement pagination for large result sets
- [ ] Add sorting options
- [ ] Create response optimization for performance
- [ ] Write integration tests

**Deliverable**: `um_list_trip_transactions` MCP tool complete

### Day 18 - MCP Server Integration
- [ ] Integrate budget tools with main MCP server
- [ ] Add tool registration and schema validation
- [ ] Implement proper error responses
- [ ] Add logging and monitoring
- [ ] Test with Claude Code MCP client
- [ ] Performance optimization

**Deliverable**: Budget tools working in MCP server

### Day 19 - Agent Interaction Testing
- [ ] Test common query patterns with Claude
- [ ] Optimize response formatting for readability
- [ ] Add contextual information and suggestions
- [ ] Test multi-trip scenarios
- [ ] Create example conversations and prompts
- [ ] Fine-tune response tone and structure

**Deliverable**: Natural language budget queries working

### Day 20 - MCP Advanced Features
- [ ] Add caching layer for frequent queries
- [ ] Implement real-time budget updates
- [ ] Add subscription model for budget changes
- [ ] Create webhook support for external integrations
- [ ] Add debugging and monitoring tools
- [ ] Performance benchmarking

**Deliverable**: Production-ready MCP integration

### Day 21 - Week 3 Integration and Testing
- [ ] End-to-end testing with real Claude interactions
- [ ] Load testing for MCP server performance
- [ ] Error scenario testing
- [ ] User experience testing with actual queries
- [ ] Documentation for MCP tools
- [ ] Demo preparation for Week 3 milestone

**Deliverable**: Complete MCP integration working

## Week 4: Automation and Production

### Day 22 - Scheduled Extraction Setup
- [ ] Create cron job configurations
- [ ] Implement incremental extraction logic
- [ ] Add checkpoint management for large extractions
- [ ] Create extraction scheduling configuration
- [ ] Add monitoring and alerting for failed extractions
- [ ] Write automation tests

**Deliverable**: Automated extraction scheduling

### Day 23 - Error Handling and Monitoring
- [ ] Implement comprehensive error logging
- [ ] Add retry logic with exponential backoff
- [ ] Create health check endpoints
- [ ] Add performance monitoring
- [ ] Implement graceful degradation for API failures
- [ ] Create error notification system

**Deliverable**: Production-grade error handling

### Day 24 - Configuration Management
- [ ] Create configuration file management
- [ ] Add environment variable support
- [ ] Implement configuration validation
- [ ] Add hot reloading for configuration changes
- [ ] Create configuration migration tools
- [ ] Write configuration documentation

**Deliverable**: Flexible configuration system

### Day 25 - Testing and Quality Assurance
- [ ] Comprehensive end-to-end testing
- [ ] Load testing with realistic data volumes
- [ ] Currency conversion edge case testing
- [ ] Duplicate detection validation
- [ ] Memory usage optimization
- [ ] Security testing for financial data

**Deliverable**: Production-ready quality assurance

### Day 26 - Documentation and Examples
- [ ] Complete user guide for budget management
- [ ] API documentation for MCP tools
- [ ] Configuration examples and templates
- [ ] Troubleshooting guide
- [ ] Create demo data and examples
- [ ] Video tutorials and walkthroughs

**Deliverable**: Complete documentation suite

### Day 27 - Performance Optimization
- [ ] Profile application performance
- [ ] Optimize database queries and file operations
- [ ] Implement caching strategies
- [ ] Reduce memory footprint
- [ ] Optimize Claude API usage
- [ ] Benchmark against performance targets

**Deliverable**: Optimized performance

### Day 28 - Final Integration and Deployment
- [ ] Final end-to-end testing
- [ ] Production deployment preparation
- [ ] Rollback plan creation
- [ ] User acceptance testing
- [ ] Final demo preparation
- [ ] Feature completion sign-off

**Deliverable**: Production-ready budget management system

## Milestones and Success Criteria

### MVP 1 (End of Day 7)
**Success Criteria**:
- [ ] Extract transactions from 5+ sample Gmail receipts with >80% accuracy
- [ ] Extract spending events from 3+ sample LimitlessAI transcripts
- [ ] Store transactions in correct YAML format
- [ ] Basic unit test coverage >80%

### MVP 2 (End of Day 14)
**Success Criteria**:
- [ ] Calculate budget for sample trip with 100% accuracy
- [ ] CLI commands working for basic operations
- [ ] Handle multiple currencies with conversion
- [ ] Integration tests passing

### MVP 3 (End of Day 21)
**Success Criteria**:
- [ ] MCP tools responding within 2 seconds
- [ ] Natural language budget queries working
- [ ] Agent can answer "How much budget left?" type questions
- [ ] Error handling for edge cases

### Production Ready (End of Day 28)
**Success Criteria**:
- [ ] Handle 1000+ transactions per trip without performance issues
- [ ] 99% uptime for MCP budget tools
- [ ] <1% false positive rate for duplicate detection
- [ ] Complete documentation and user training materials
- [ ] Automated monitoring and alerting operational

## Risk Mitigation

### High Risk Tasks
1. **Day 4**: Claude API integration (API limits, costs)
2. **Day 16**: MCP tool performance (response times)
3. **Day 22**: Scheduled automation (reliability)

### Mitigation Strategies
1. **Claude API**: Implement fallback to rule-based extraction
2. **Performance**: Add caching and pagination
3. **Automation**: Comprehensive error handling and monitoring

### Dependencies
- Claude API access and rate limits
- Existing Gmail and LimitlessAI connectors
- MCP server architecture
- Trip data in structured format

## Success Metrics

### Technical Metrics
- Transaction extraction accuracy: >85%
- Budget calculation accuracy: 100%
- MCP tool response time: <2 seconds
- Test coverage: >85%

### User Experience Metrics
- Agent query success rate: >90%
- Time to extract and calculate budget: <30 seconds
- User satisfaction with natural language responses: >8/10
- Documentation completeness score: >90%

This task breakdown provides a detailed roadmap for implementing budget management as a core feature of the Universal Memory system, with clear deliverables and success criteria for each phase.