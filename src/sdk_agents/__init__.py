"""
SDK-based agents using Claude Agent SDK.

This module contains modernized agents built with the Claude Agent SDK,
featuring:
- Native tool use / function calling
- Structured outputs with JSON schemas
- Prompt caching for efficiency
- Agentic loops for multi-turn reasoning
- MCP (Model Context Protocol) integration

Quick Start:
    >>> from src.sdk_agents import create_orchestrator
    >>> orchestrator = create_orchestrator(api_key="your-api-key")
    >>> result = orchestrator.analyze_campaign(
    ...     campaign_id="Q4-2024",
    ...     campaign_name="Holiday Campaign",
    ...     dashboard_images=["dashboard.png"],
    ...     business_context={"industry": "SaaS", "business_model": "B2B"}
    ... )
    >>> print(f"Grade: {result.overall_grade}")
"""

# Schemas
from .schemas import (
    VisionAnalysisRequest,
    VisionAnalysisResponse,
    MetricExtraction,
    ChartDescription,
    PlatformDetection,
    DateRangeExtraction,
    ReasoningRequest,
    ReasoningResponse,
    ChannelInsight,
    CrossChannelInsight,
    PerformanceAnomaly,
    Recommendation,
    BenchmarkComparison,
    BenchmarkAnalysisResponse,
    VisualizationSpec,
    VisualizationPlanResponse,
    CampaignAnalysisResult,
)

# Tools
from .tools import (
    query_campaign_database,
    load_campaign_csv,
    get_benchmark_data,
    compare_to_benchmark,
    search_knowledge_base,
    get_knowledge_category_list,
    calculate_channel_metrics,
    generate_visualization_config,
    AVAILABLE_TOOLS,
    get_tool_descriptions,
)

# Agents
from .vision_agent_sdk import VisionAgentSDK, BatchVisionAnalyzer, create_vision_agent
from .reasoning_agent_sdk import ReasoningAgentSDK, create_reasoning_agent

# Orchestrator
from .orchestrator import (
    PCAOrchestrator,
    BatchPCAOrchestrator,
    create_orchestrator,
    create_batch_orchestrator,
)

__all__ = [
    # === Schemas ===
    # Vision
    "VisionAnalysisRequest",
    "VisionAnalysisResponse",
    "MetricExtraction",
    "ChartDescription",
    "PlatformDetection",
    "DateRangeExtraction",
    # Reasoning
    "ReasoningRequest",
    "ReasoningResponse",
    "ChannelInsight",
    "CrossChannelInsight",
    "PerformanceAnomaly",
    "Recommendation",
    # Benchmark
    "BenchmarkComparison",
    "BenchmarkAnalysisResponse",
    # Visualization
    "VisualizationSpec",
    "VisualizationPlanResponse",
    # Complete Analysis
    "CampaignAnalysisResult",

    # === Tools ===
    "query_campaign_database",
    "load_campaign_csv",
    "get_benchmark_data",
    "compare_to_benchmark",
    "search_knowledge_base",
    "get_knowledge_category_list",
    "calculate_channel_metrics",
    "generate_visualization_config",
    "AVAILABLE_TOOLS",
    "get_tool_descriptions",

    # === Agents ===
    "VisionAgentSDK",
    "BatchVisionAnalyzer",
    "create_vision_agent",
    "ReasoningAgentSDK",
    "create_reasoning_agent",

    # === Orchestrator ===
    "PCAOrchestrator",
    "BatchPCAOrchestrator",
    "create_orchestrator",
    "create_batch_orchestrator",
]

# Version info
__version__ = "1.0.0-sdk"
__author__ = "PCA Team"
__description__ = "Claude Agent SDK-based Post Campaign Analysis System"
