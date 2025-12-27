# SDK-Based PCA Architecture

## Overview

The PCA (Post Campaign Analysis) system has been rebuilt using the **Claude Agent SDK** with modern agentic patterns. This document describes the architecture, features, and usage of the new SDK-based system.

## Architecture

### Multi-Agent System

```
┌─────────────────────────────────────────────────────────┐
│                   PCA Orchestrator                       │
│  (Coordinates workflow, manages agent communication)     │
└─────────────────┬───────────────────────────────────────┘
                  │
          ┌───────┴────────┐
          │                │
    ┌─────▼─────┐    ┌────▼─────┐
    │  Vision   │    │Reasoning │
    │  Agent    │───▶│  Agent   │
    │  (SDK)    │    │  (SDK)   │
    └───────────┘    └────┬─────┘
                          │
                    ┌─────▼──────┐
                    │   Tools    │
                    │ (MCP-based)│
                    └────────────┘
                          │
          ┌───────────────┼───────────────┐
          │               │               │
    ┌─────▼─────┐  ┌─────▼──────┐ ┌─────▼────────┐
    │ Database  │  │ Knowledge  │ │ Benchmarks   │
    │  Queries  │  │   Base     │ │   Engine     │
    └───────────┘  │  (RAG)     │ └──────────────┘
                   └────────────┘
```

### Component Breakdown

#### 1. **Vision Agent SDK** (`vision_agent_sdk.py`)

**Purpose:** Extract structured data from campaign dashboard screenshots

**Features:**
- ✅ Native Claude vision API (multimodal)
- ✅ Structured outputs with JSON schema
- ✅ Automatic validation via Pydantic
- ✅ Platform detection (Google Ads, Meta, LinkedIn, etc.)
- ✅ Metric extraction with confidence scores
- ✅ Chart/visualization analysis
- ✅ Batch processing support

**Models Used:**
- Primary: `claude-3-5-sonnet-20241022` (best vision + reasoning balance)
- Alternative: `claude-3-5-haiku` (faster, lower cost)

**Output:** `VisionAnalysisResponse` (structured)

#### 2. **Reasoning Agent SDK** (`reasoning_agent_sdk.py`)

**Purpose:** Analyze campaign performance, generate insights and recommendations

**Features:**
- ✅ Tool use / function calling
- ✅ Agentic loops (multi-turn reasoning)
- ✅ Structured outputs for consistency
- ✅ Prompt caching (90% cost reduction on repeated context)
- ✅ Knowledge base integration
- ✅ Benchmark comparisons
- ✅ Cross-channel analysis

**Tools Available:**
- `search_knowledge_base` - RAG-powered best practices
- `get_benchmark_data` - Industry benchmarks
- `compare_to_benchmark` - Performance comparisons
- `calculate_channel_metrics` - Derived metrics (CTR, CPC, ROAS)
- `query_campaign_database` - Historical data access

**Output:** `ReasoningResponse` (structured)

#### 3. **PCA Orchestrator** (`orchestrator.py`)

**Purpose:** Coordinate multi-agent workflow

**Workflow:**
1. **Vision Analysis** - Extract data from dashboard screenshots
2. **Data Consolidation** - Merge multi-platform data
3. **Reasoning Analysis** - Analyze with tool use
4. **Final Synthesis** - Generate complete campaign analysis

**Modes:**
- **Synchronous** - Real-time analysis
- **Batch** - Cost-optimized (50% discount) for non-urgent analysis

**Output:** `CampaignAnalysisResult` (complete structured report)

---

## Key Features

### 1. **Structured Outputs (JSON Schema)**

All agent outputs are validated against Pydantic schemas:

```python
from src.sdk_agents import VisionAgentSDK

agent = VisionAgentSDK(api_key=api_key)
result = agent.analyze_dashboard("dashboard.png")

# Result is guaranteed to match VisionAnalysisResponse schema
assert isinstance(result, VisionAnalysisResponse)
assert all(isinstance(m, MetricExtraction) for m in result.metrics)
```

**Benefits:**
- ✅ No parsing errors
- ✅ Type safety
- ✅ Automatic validation
- ✅ Consistent outputs

### 2. **Tool Use / Function Calling**

Reasoning agent can call tools to enhance analysis:

```python
# Agent automatically calls tools as needed:
reasoning_agent.analyze_campaign(...)

# Example tool call flow:
# 1. Agent: "I need benchmark data for SaaS B2B"
# 2. System: Calls get_benchmark_data(industry="SaaS", business_model="B2B")
# 3. Agent: Uses benchmark data in analysis
# 4. Agent: "Now I need knowledge about B2B attribution..."
# 5. System: Calls search_knowledge_base(query="B2B attribution best practices")
# 6. Agent: Synthesizes final insights
```

**Available Tools:**
- Database queries
- Knowledge base search (RAG)
- Benchmark retrieval
- Metric calculations
- Visualization config generation

### 3. **Prompt Caching**

System prompts and knowledge base context are cached for efficiency:

```python
# First call: Full cost
result1 = reasoning_agent.analyze_campaign(...)

# Subsequent calls: 90% reduction on cached context
result2 = reasoning_agent.analyze_campaign(...)
```

**Cache Efficiency:**
- System prompt: ~2,000 tokens (cached)
- Knowledge base context: ~5,000 tokens (cached when used)
- **Savings:** 6,300 tokens → 630 tokens (90% reduction)

### 4. **Agentic Loops**

Multi-turn reasoning for deep analysis:

```
Turn 1: Initial analysis
  ↓
Turn 2: Identify data gaps → Call tools
  ↓
Turn 3: Analyze tool results → More tools if needed
  ↓
Turn 4: Synthesis
  ↓
Turn 5: Final structured output
```

Configurable via `max_iterations` parameter.

### 5. **Batch Processing**

Process multiple campaigns efficiently:

```python
from src.sdk_agents import create_batch_orchestrator

batch_orch = create_batch_orchestrator(api_key=api_key)

campaigns = [
    {"campaign_id": "C1", "campaign_name": "Q4 Campaign", ...},
    {"campaign_id": "C2", "campaign_name": "Holiday Sale", ...},
    # ... more campaigns
]

results = await batch_orch.analyze_campaigns_batch(campaigns)
```

**Benefits:**
- 50% cost reduction (Batch API)
- Concurrent processing
- Fault tolerance (one failure doesn't stop others)

---

## Data Flow

### Complete Analysis Flow

```
Input: Dashboard Image(s) + Business Context
  │
  ▼
┌──────────────────────┐
│   Vision Agent       │
│  - Load image        │
│  - Detect platform   │
│  - Extract metrics   │
│  - Analyze charts    │
└──────┬───────────────┘
       │
       │ VisionAnalysisResponse
       ▼
┌──────────────────────┐
│  Reasoning Agent     │
│  ┌────────────────┐  │
│  │ Initial Review │  │
│  └────┬───────────┘  │
│       │              │
│  ┌────▼───────────┐  │
│  │ Tool Calls     │  │
│  │ - Benchmarks   │  │
│  │ - Knowledge    │  │
│  │ - Calculations │  │
│  └────┬───────────┘  │
│       │              │
│  ┌────▼───────────┐  │
│  │ Synthesis      │  │
│  └────────────────┘  │
└──────┬───────────────┘
       │
       │ ReasoningResponse
       ▼
┌──────────────────────┐
│   Orchestrator       │
│  - Combine results   │
│  - Calculate grade   │
│  - Generate report   │
└──────┬───────────────┘
       │
       │ CampaignAnalysisResult
       ▼
Output: Complete Structured Analysis
```

---

## Schemas Reference

### Vision Analysis

```python
class VisionAnalysisResponse(BaseModel):
    platform_detection: PlatformDetection
    date_range: Optional[DateRangeExtraction]
    campaign_name: Optional[str]
    metrics: List[MetricExtraction]
    charts: List[ChartDescription]
    dashboard_quality: Literal["excellent", "good", "fair", "poor"]
    extraction_notes: List[str]
    recommended_actions: List[str]
```

### Reasoning Analysis

```python
class ReasoningResponse(BaseModel):
    executive_summary: str
    overall_performance_score: float  # 0-100
    performance_tier: Literal["excellent", "good", "needs_improvement", "underperforming"]
    channel_insights: List[ChannelInsight]
    cross_channel_insights: List[CrossChannelInsight]
    anomalies: List[PerformanceAnomaly]
    recommendations: List[Recommendation]
    key_achievements: List[str]
    immediate_actions: List[str]
```

### Complete Analysis

```python
class CampaignAnalysisResult(BaseModel):
    campaign_id: str
    campaign_name: str
    analysis_timestamp: str
    vision_analysis: VisionAnalysisResponse
    reasoning_analysis: ReasoningResponse
    benchmark_analysis: Optional[BenchmarkAnalysisResponse]
    visualization_plan: Optional[VisualizationPlanResponse]
    overall_grade: Literal["A+", "A", "A-", "B+", "B", "B-", "C+", "C", "C-", "D", "F"]
    confidence_level: Literal["very_high", "high", "medium", "low"]
    suggested_next_analysis: List[str]
```

---

## Usage Examples

### Simple Analysis

```python
from src.sdk_agents import create_orchestrator

orchestrator = create_orchestrator(api_key="YOUR_API_KEY")

result = orchestrator.analyze_campaign(
    campaign_id="Q4-2024-001",
    campaign_name="Holiday Campaign",
    dashboard_images=["dashboard.png"],
    business_context={
        "industry": "E-commerce",
        "business_model": "B2C"
    }
)

print(f"Grade: {result.overall_grade}")
print(f"Summary: {result.reasoning_analysis.executive_summary}")
```

### Vision Only

```python
from src.sdk_agents import VisionAgentSDK

vision_agent = VisionAgentSDK(api_key="YOUR_API_KEY")

result = vision_agent.analyze_dashboard(
    image_path="dashboard.png",
    expected_platform="google_ads"
)

print(f"Platform: {result.platform_detection.platform}")
print(f"Metrics extracted: {len(result.metrics)}")
```

### Reasoning with Custom Context

```python
from src.sdk_agents import ReasoningAgentSDK

reasoning_agent = ReasoningAgentSDK(api_key="YOUR_API_KEY")

result = reasoning_agent.analyze_campaign(
    campaign_id="C123",
    vision_results=vision_results,  # From vision agent
    business_context={
        "industry": "SaaS",
        "business_model": "B2B",
        "sales_cycle_length": 90,
        "target_cac": 500
    }
)

for rec in result.recommendations:
    print(f"[{rec.priority}] {rec.title}")
```

---

## Performance & Cost

### Token Optimization

**Without Caching:**
- Vision analysis: ~1,500 tokens/image
- Reasoning analysis: ~8,000 tokens/campaign
- **Total: ~9,500 tokens per campaign**

**With Caching (after first run):**
- Vision analysis: ~1,500 tokens (no cache benefit for image)
- Reasoning analysis: ~2,700 tokens (cached system prompt)
- **Total: ~4,200 tokens per campaign (56% reduction)**

### Cost Estimates (Claude 3.5 Sonnet)

**Per Campaign Analysis:**
- Input: ~4,200 tokens @ $3/MTok = **$0.0126**
- Output: ~1,500 tokens @ $15/MTok = **$0.0225**
- **Total: ~$0.035 per campaign**

**Batch Mode (50% discount):**
- **Total: ~$0.0175 per campaign**

**Cost Comparison:**
- Old system (multiple API calls): ~$0.12/campaign
- **New SDK system: ~$0.035/campaign (70% reduction)**

---

## Configuration

### Environment Variables

```bash
# Required
export ANTHROPIC_API_KEY="your-api-key"

# Optional
export PCA_VISION_MODEL="claude-3-5-sonnet-20241022"
export PCA_REASONING_MODEL="claude-3-5-sonnet-20241022"
export PCA_ENABLE_CACHING="true"
export PCA_MAX_ITERATIONS="5"
```

### Programmatic Configuration

```python
from src.sdk_agents import PCAOrchestrator

orchestrator = PCAOrchestrator(
    api_key="your-api-key",
    vision_model="claude-3-5-sonnet-20241022",
    reasoning_model="claude-3-5-sonnet-20241022",
    enable_caching=True
)
```

---

## Migration from Old System

See [MIGRATION.md](./MIGRATION.md) for detailed migration guide.

**Quick comparison:**

| Feature | Old System | New SDK System |
|---------|-----------|----------------|
| Vision API | OpenAI GPT-4V | Claude Native Vision |
| Structured Output | Manual parsing | JSON Schema (guaranteed) |
| Tool Use | Manual | Native SDK tools |
| Caching | None | 90% reduction on context |
| Cost/campaign | ~$0.12 | ~$0.035 (70% lower) |
| Multi-turn | Limited | Full agentic loops |
| Type Safety | Partial | Full (Pydantic) |

---

## Best Practices

### 1. **Use Caching**
Enable caching for production to save costs:
```python
orchestrator = create_orchestrator(api_key=api_key, enable_caching=True)
```

### 2. **Batch Non-Urgent Analysis**
Use batch mode for overnight analysis:
```python
batch_orch = create_batch_orchestrator(api_key=api_key)
results = await batch_orch.analyze_campaigns_batch(campaigns)
```

### 3. **Provide Business Context**
Always include business context for better insights:
```python
business_context = {
    "industry": "SaaS",
    "business_model": "B2B",
    "sales_cycle_length": 90,
    "target_cac": 500,
    "target_ltv": 5000
}
```

### 4. **Handle Errors Gracefully**
```python
try:
    result = orchestrator.analyze_campaign(...)
except Exception as e:
    logger.error(f"Analysis failed: {e}")
    # Fallback logic
```

### 5. **Monitor Confidence**
Check confidence levels in results:
```python
if result.confidence_level == "low":
    # Request manual review
    # Or reprocess with higher quality images
```

---

## Troubleshooting

### Common Issues

**Issue: "Platform detection confidence low"**
- Solution: Provide `expected_platform` parameter
- Check image quality (should be "good" or "excellent")

**Issue: "Tool call failed"**
- Solution: Check that knowledge base is initialized
- Verify database connectivity

**Issue: "Analysis seems shallow"**
- Solution: Increase `max_iterations` (default: 5)
- Provide more business context

**Issue: "High costs"**
- Solution: Enable caching
- Use batch mode for bulk analysis
- Consider using Haiku for non-critical analysis

---

## Future Enhancements

- [ ] Extended context (200K tokens) for historical analysis
- [ ] Message batching API integration
- [ ] Real-time streaming results
- [ ] Multi-agent collaboration (specialist agents)
- [ ] Custom tool definitions via MCP servers
- [ ] Integration with attribution models
- [ ] Automated A/B test analysis

---

## Support

For issues or questions:
- GitHub Issues: [pca_agent/issues](https://github.com/yourusername/pca_agent/issues)
- Documentation: [/docs](../docs/)
- Examples: [/examples](../examples/)
