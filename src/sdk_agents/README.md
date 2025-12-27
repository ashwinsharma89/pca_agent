# SDK-Based PCA Agents

Modern Claude Agent SDK-based implementation of the Post Campaign Analysis system.

## Features

✅ **Native Vision API** - Claude's built-in vision capabilities for dashboard analysis
✅ **Structured Outputs** - JSON schema-validated responses (zero parsing errors)
✅ **Tool Use** - Function calling for database, knowledge base, and benchmarks
✅ **Agentic Loops** - Multi-turn reasoning for deep analysis
✅ **Prompt Caching** - 90% cost reduction on repeated context
✅ **Batch Processing** - 50% discount for non-urgent analyses
✅ **Type Safety** - Full Pydantic validation and IDE support

## Quick Start

```python
from src.sdk_agents import create_orchestrator

# Initialize orchestrator
orchestrator = create_orchestrator(
    api_key="your-anthropic-api-key",
    enable_caching=True
)

# Analyze campaign
result = orchestrator.analyze_campaign(
    campaign_id="Q4-2024-001",
    campaign_name="Holiday Campaign",
    dashboard_images=["dashboard1.png", "dashboard2.png"],
    business_context={
        "industry": "SaaS",
        "business_model": "B2B",
        "target_cac": 500
    }
)

# Access structured results
print(f"Grade: {result.overall_grade}")
print(f"Score: {result.reasoning_analysis.overall_performance_score}/100")

for rec in result.reasoning_analysis.recommendations:
    print(f"[{rec.priority}] {rec.title}")
```

## Architecture

```
PCAOrchestrator
    ├── VisionAgentSDK (Claude Vision API)
    │   ├── Platform detection
    │   ├── Metric extraction
    │   └── Chart analysis
    │
    └── ReasoningAgentSDK (Claude with Tools)
        ├── Tool: search_knowledge_base (RAG)
        ├── Tool: get_benchmark_data
        ├── Tool: calculate_channel_metrics
        └── Tool: query_campaign_database
```

## Components

### Vision Agent

Extracts structured data from dashboard screenshots:

```python
from src.sdk_agents import VisionAgentSDK

vision_agent = VisionAgentSDK(api_key=api_key)
result = vision_agent.analyze_dashboard("dashboard.png")

# Structured output guaranteed
for metric in result.metrics:
    print(f"{metric.metric_name}: {metric.metric_value}")
```

**Output:** `VisionAnalysisResponse` with validated schemas

### Reasoning Agent

Analyzes performance with tool use:

```python
from src.sdk_agents import ReasoningAgentSDK

reasoning_agent = ReasoningAgentSDK(api_key=api_key, enable_caching=True)
result = reasoning_agent.analyze_campaign(
    campaign_id="C123",
    vision_results=vision_results,
    business_context=context
)

# Access insights
for insight in result.channel_insights:
    print(f"[{insight.impact_level}] {insight.title}")
```

**Output:** `ReasoningResponse` with insights, recommendations, anomalies

### Orchestrator

Coordinates the complete workflow:

```python
from src.sdk_agents import PCAOrchestrator

orchestrator = PCAOrchestrator(
    api_key=api_key,
    vision_model="claude-3-5-sonnet-20241022",
    reasoning_model="claude-3-5-sonnet-20241022",
    enable_caching=True
)

result = orchestrator.analyze_campaign(...)
```

**Output:** `CampaignAnalysisResult` with complete structured analysis

## Schemas

All outputs are Pydantic models with guaranteed structure:

### VisionAnalysisResponse
- `platform_detection`: Detected platform with confidence
- `metrics`: List of `MetricExtraction` objects
- `charts`: List of `ChartDescription` objects
- `dashboard_quality`: Quality rating
- `extraction_notes`: Processing notes

### ReasoningResponse
- `executive_summary`: High-level summary
- `overall_performance_score`: 0-100 score
- `channel_insights`: List of `ChannelInsight`
- `cross_channel_insights`: List of `CrossChannelInsight`
- `anomalies`: List of `PerformanceAnomaly`
- `recommendations`: List of `Recommendation`
- `immediate_actions`: Action items

### CampaignAnalysisResult
- `vision_analysis`: Complete vision results
- `reasoning_analysis`: Complete reasoning results
- `overall_grade`: A+ to F letter grade
- `confidence_level`: Analysis confidence
- `suggested_next_analysis`: Follow-up suggestions

## Tools

Available tools for reasoning agent:

| Tool | Purpose | Example |
|------|---------|---------|
| `search_knowledge_base` | RAG-powered best practices | "B2B LinkedIn strategies" |
| `get_benchmark_data` | Industry benchmarks | SaaS B2B CTR benchmarks |
| `compare_to_benchmark` | Performance comparison | Compare 3% CTR to industry |
| `calculate_channel_metrics` | Derive metrics | Calculate CTR, CPC, ROAS |
| `query_campaign_database` | Historical data | Past campaign performance |

## Advanced Features

### Prompt Caching

Reduce costs by 90% on repeated context:

```python
# Enable caching (recommended)
orchestrator = create_orchestrator(api_key=api_key, enable_caching=True)

# First call: Full cost
result1 = orchestrator.analyze_campaign(...)

# Subsequent calls: 90% reduction on cached context
result2 = orchestrator.analyze_campaign(...)
```

### Batch Processing

Process multiple campaigns with 50% discount:

```python
from src.sdk_agents import create_batch_orchestrator

batch_orch = create_batch_orchestrator(api_key=api_key)

campaigns = [
    {"campaign_id": "C1", "campaign_name": "Holiday", ...},
    {"campaign_id": "C2", "campaign_name": "Q4 Sale", ...},
]

results = await batch_orch.analyze_campaigns_batch(campaigns)
```

### Agentic Loops

Multi-turn reasoning for deep analysis:

```python
# Configure max iterations
result = reasoning_agent.analyze_campaign(
    campaign_id="C123",
    vision_results=vision_results,
    max_iterations=5  # Default: 5
)

# Agent will:
# 1. Analyze vision data
# 2. Call tools to gather benchmarks
# 3. Call tools to search knowledge base
# 4. Synthesize insights
# 5. Generate recommendations
```

## Cost Analysis

### Per Campaign Cost (Claude 3.5 Sonnet)

**Without Caching:**
- Vision: ~1,500 tokens @ $3/MTok = $0.0045
- Reasoning: ~8,000 tokens @ $3/MTok = $0.024
- **Total: ~$0.029/campaign**

**With Caching (after first run):**
- Vision: ~1,500 tokens = $0.0045
- Reasoning: ~2,700 tokens @ $0.30/MTok (cached) = $0.0008
- **Total: ~$0.005/campaign (83% reduction)**

**Batch Mode:**
- **50% discount on all tokens**
- **Total: ~$0.0025/campaign**

### Comparison to Legacy System

| System | Cost/Campaign | Improvement |
|--------|---------------|-------------|
| Legacy (OpenAI + basic Anthropic) | $0.12 | Baseline |
| SDK (no cache) | $0.029 | 76% cheaper |
| SDK (with cache) | $0.005 | **96% cheaper** |
| SDK (batch + cache) | $0.0025 | **98% cheaper** |

## Examples

See [examples/sdk_usage_example.py](../../examples/sdk_usage_example.py) for complete examples:

- Simple campaign analysis
- Vision-only extraction
- Reasoning with tool use
- Multi-platform analysis
- Batch processing

## Documentation

- [SDK Architecture](../../docs/SDK_ARCHITECTURE.md) - Complete architecture guide
- [Migration Guide](../../docs/MIGRATION.md) - Migrate from legacy system
- [API Reference](../../docs/API_REFERENCE.md) - Complete API documentation

## Requirements

```bash
# Core dependencies
anthropic>=0.34.0
anthropic-agent-sdk>=0.2.0
pydantic>=2.10.0

# Optional
faiss-cpu>=1.7.4  # For knowledge base
sentence-transformers>=2.2.0  # For embeddings
```

Install with:
```bash
pip install -r requirements.txt
```

## Environment Setup

```bash
# Required
export ANTHROPIC_API_KEY="your-api-key"

# Optional configuration
export PCA_VISION_MODEL="claude-3-5-sonnet-20241022"
export PCA_REASONING_MODEL="claude-3-5-sonnet-20241022"
export PCA_ENABLE_CACHING="true"
export PCA_MAX_ITERATIONS="5"
```

## Testing

Run tests:
```bash
pytest tests/sdk_agents/
```

Run with coverage:
```bash
pytest tests/sdk_agents/ --cov=src/sdk_agents --cov-report=html
```

## Performance Tips

1. **Enable Caching** - Always use `enable_caching=True` in production
2. **Use Batch Mode** - For non-urgent analysis (overnight processing)
3. **Provide Business Context** - Better context = better insights
4. **Check Confidence** - Monitor `confidence_level` in results
5. **Adjust Iterations** - Increase for deeper analysis, decrease for speed

## Troubleshooting

### Low Confidence Results
- Check dashboard image quality
- Provide `expected_platform` to vision agent
- Add more business context

### High API Costs
- Ensure caching is enabled
- Use batch mode for bulk processing
- Consider Haiku model for non-critical analysis

### Tool Call Failures
- Check knowledge base initialization
- Verify database connectivity
- Review tool input validation

## Version History

- **1.0.0-sdk** (2025-12-27) - Initial SDK implementation
  - Native Claude vision API
  - Structured outputs with JSON schema
  - Tool use and agentic loops
  - Prompt caching support
  - Batch processing capability

## License

See [LICENSE](../../LICENSE) for details.

## Support

- Issues: [GitHub Issues](https://github.com/yourusername/pca_agent/issues)
- Docs: [/docs](../../docs/)
- Examples: [/examples](../../examples/)
