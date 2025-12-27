"""
Structured output schemas for SDK-based agents.

These Pydantic models define the expected output format for each agent,
enabling Claude's native structured output (JSON schema) feature.
"""
from typing import List, Dict, Optional, Any, Literal
from pydantic import BaseModel, Field
from datetime import date
from enum import Enum


# ============================================================================
# VISION AGENT SCHEMAS
# ============================================================================

class MetricExtraction(BaseModel):
    """A single extracted metric from a dashboard screenshot."""
    metric_name: str = Field(..., description="Name of the metric (e.g., 'Impressions', 'CTR', 'CPC')")
    metric_value: float = Field(..., description="Numeric value of the metric")
    metric_unit: Optional[str] = Field(None, description="Unit (e.g., '%', '$', 'count')")
    metric_type: Literal["count", "rate", "currency", "percentage", "duration"] = Field(
        ...,
        description="Type of metric"
    )
    confidence: float = Field(..., ge=0.0, le=1.0, description="Extraction confidence (0-1)")
    location: Optional[str] = Field(None, description="Location in image (e.g., 'top-right', 'summary card')")


class ChartDescription(BaseModel):
    """Description of a chart extracted from a dashboard."""
    chart_type: Literal["line", "bar", "pie", "area", "scatter", "table", "heatmap"] = Field(
        ...,
        description="Type of chart"
    )
    chart_title: str = Field(..., description="Title of the chart")
    primary_metric: str = Field(..., description="Primary metric shown (e.g., 'Impressions over time')")
    insights: List[str] = Field(
        default_factory=list,
        description="Visual insights from the chart (trends, anomalies, patterns)"
    )
    data_points: Optional[int] = Field(None, description="Approximate number of data points visible")
    notable_features: List[str] = Field(
        default_factory=list,
        description="Notable features (e.g., 'spike on 12/15', 'declining trend', 'outlier detected')"
    )


class PlatformDetection(BaseModel):
    """Platform detection result."""
    platform: Literal[
        "google_ads",
        "meta_ads",
        "linkedin_ads",
        "snapchat_ads",
        "dv360",
        "cm360",
        "tiktok_ads",
        "twitter_ads",
        "unknown"
    ] = Field(..., description="Detected advertising platform")
    confidence: float = Field(..., ge=0.0, le=1.0, description="Detection confidence (0-1)")
    detected_features: List[str] = Field(
        default_factory=list,
        description="Features that led to this detection (UI elements, branding, etc.)"
    )


class DateRangeExtraction(BaseModel):
    """Extracted date range from dashboard."""
    start_date: Optional[str] = Field(None, description="Start date (ISO format YYYY-MM-DD)")
    end_date: Optional[str] = Field(None, description="End date (ISO format YYYY-MM-DD)")
    display_text: Optional[str] = Field(None, description="Original date range text as displayed")
    confidence: float = Field(..., ge=0.0, le=1.0, description="Extraction confidence")


class VisionAnalysisResponse(BaseModel):
    """Complete response from Vision Agent analysis."""
    platform_detection: PlatformDetection = Field(..., description="Detected platform")
    date_range: Optional[DateRangeExtraction] = Field(None, description="Extracted date range")
    campaign_name: Optional[str] = Field(None, description="Detected campaign name")

    # Extracted data
    metrics: List[MetricExtraction] = Field(
        default_factory=list,
        description="All extracted metrics from the dashboard"
    )
    charts: List[ChartDescription] = Field(
        default_factory=list,
        description="All detected charts and visualizations"
    )

    # Overall analysis
    dashboard_quality: Literal["excellent", "good", "fair", "poor"] = Field(
        ...,
        description="Quality of the dashboard screenshot for analysis"
    )
    extraction_notes: List[str] = Field(
        default_factory=list,
        description="Notes about the extraction process, potential issues, or unclear elements"
    )
    recommended_actions: List[str] = Field(
        default_factory=list,
        description="Recommended actions based on what's visible"
    )


# ============================================================================
# REASONING AGENT SCHEMAS
# ============================================================================

class ChannelInsight(BaseModel):
    """Insight for a specific channel."""
    channel_name: str = Field(..., description="Channel/platform name")
    insight_type: Literal[
        "performance",
        "efficiency",
        "opportunity",
        "risk",
        "trend",
        "anomaly"
    ] = Field(..., description="Type of insight")
    title: str = Field(..., description="Concise insight title")
    description: str = Field(..., description="Detailed description of the insight")
    supporting_metrics: List[str] = Field(
        default_factory=list,
        description="Metrics that support this insight"
    )
    impact_level: Literal["critical", "high", "medium", "low"] = Field(
        ...,
        description="Impact level of this insight"
    )
    confidence: float = Field(..., ge=0.0, le=1.0, description="Confidence in this insight")


class CrossChannelInsight(BaseModel):
    """Cross-channel analysis insight."""
    insight_type: Literal[
        "attribution",
        "synergy",
        "cannibalization",
        "complementary",
        "sequential_impact"
    ] = Field(..., description="Type of cross-channel insight")
    title: str = Field(..., description="Insight title")
    description: str = Field(..., description="Detailed description")
    involved_channels: List[str] = Field(..., description="Channels involved in this insight")
    impact_score: float = Field(..., ge=0.0, le=10.0, description="Impact score (0-10)")
    recommended_action: Optional[str] = Field(None, description="Recommended action")


class PerformanceAnomaly(BaseModel):
    """Detected performance anomaly."""
    anomaly_type: Literal["spike", "drop", "plateau", "inconsistency", "unexpected_pattern"]
    channel: str = Field(..., description="Affected channel")
    metric: str = Field(..., description="Affected metric")
    description: str = Field(..., description="Description of the anomaly")
    severity: Literal["critical", "high", "medium", "low"]
    potential_causes: List[str] = Field(default_factory=list, description="Potential causes")
    investigation_steps: List[str] = Field(
        default_factory=list,
        description="Recommended steps to investigate"
    )


class Recommendation(BaseModel):
    """Strategic recommendation."""
    category: Literal[
        "budget_optimization",
        "creative_strategy",
        "audience_targeting",
        "bidding_strategy",
        "channel_mix",
        "timing_optimization",
        "technical_improvement"
    ]
    priority: Literal["critical", "high", "medium", "low"]
    title: str = Field(..., description="Recommendation title")
    description: str = Field(..., description="Detailed recommendation")
    expected_impact: str = Field(..., description="Expected impact if implemented")
    implementation_difficulty: Literal["easy", "medium", "hard"]
    estimated_timeline: str = Field(..., description="Estimated implementation timeline")
    affected_channels: List[str] = Field(default_factory=list)


class ReasoningResponse(BaseModel):
    """Complete response from Reasoning Agent."""
    executive_summary: str = Field(
        ...,
        description="High-level executive summary of campaign performance"
    )

    # Performance analysis
    overall_performance_score: float = Field(
        ...,
        ge=0.0,
        le=100.0,
        description="Overall campaign performance score (0-100)"
    )
    performance_tier: Literal["excellent", "good", "needs_improvement", "underperforming"]

    # Channel-specific insights
    channel_insights: List[ChannelInsight] = Field(
        default_factory=list,
        description="Insights for each channel"
    )

    # Cross-channel analysis
    cross_channel_insights: List[CrossChannelInsight] = Field(
        default_factory=list,
        description="Cross-channel insights and interactions"
    )

    # Anomalies and risks
    anomalies: List[PerformanceAnomaly] = Field(
        default_factory=list,
        description="Detected anomalies requiring attention"
    )

    # Recommendations
    recommendations: List[Recommendation] = Field(
        ...,
        description="Strategic recommendations prioritized by impact"
    )

    # Key achievements
    key_achievements: List[str] = Field(
        default_factory=list,
        description="Notable successes and achievements"
    )

    # Next steps
    immediate_actions: List[str] = Field(
        default_factory=list,
        description="Immediate actions to take (within 24-48 hours)"
    )


# ============================================================================
# BENCHMARK AGENT SCHEMAS
# ============================================================================

class BenchmarkComparison(BaseModel):
    """Benchmark comparison result."""
    metric_name: str
    campaign_value: float
    benchmark_value: float
    benchmark_source: str = Field(..., description="Source of benchmark (industry, historical, etc.)")
    performance_vs_benchmark: Literal["exceeds", "meets", "below", "significantly_below"]
    percentage_difference: float = Field(..., description="Percentage difference from benchmark")
    interpretation: str = Field(..., description="What this comparison means")


class BenchmarkAnalysisResponse(BaseModel):
    """Benchmark analysis response."""
    industry_vertical: str
    business_model: Literal["B2B", "B2C", "B2B2C"]

    comparisons: List[BenchmarkComparison] = Field(
        default_factory=list,
        description="Benchmark comparisons for each metric"
    )

    overall_assessment: str = Field(
        ...,
        description="Overall assessment vs benchmarks"
    )

    competitive_position: Literal[
        "industry_leader",
        "above_average",
        "average",
        "below_average",
        "needs_improvement"
    ]


# ============================================================================
# VISUALIZATION AGENT SCHEMAS
# ============================================================================

class VisualizationSpec(BaseModel):
    """Specification for a single visualization."""
    viz_id: str = Field(..., description="Unique visualization ID")
    viz_type: Literal[
        "line_chart",
        "bar_chart",
        "stacked_bar",
        "pie_chart",
        "funnel",
        "heatmap",
        "scatter",
        "waterfall",
        "gauge"
    ]
    title: str
    description: str = Field(..., description="What this visualization shows")

    # Data specification
    metrics: List[str] = Field(..., description="Metrics to visualize")
    dimensions: List[str] = Field(default_factory=list, description="Dimensions (x-axis, groupings)")
    filters: Optional[Dict[str, Any]] = Field(None, description="Filters to apply to data")

    # Styling
    color_scheme: Optional[str] = Field(None, description="Color scheme to use")
    layout: Optional[Dict[str, Any]] = Field(None, description="Layout configuration")

    # Priority
    priority: int = Field(..., ge=1, le=10, description="Display priority (1=highest)")
    slide_position: Optional[int] = Field(None, description="Suggested slide position in report")


class VisualizationPlanResponse(BaseModel):
    """Visualization plan from Visualization Agent."""
    visualizations: List[VisualizationSpec] = Field(
        ...,
        description="Ordered list of visualizations to create"
    )

    narrative_flow: str = Field(
        ...,
        description="How these visualizations tell the campaign story"
    )

    slide_outline: List[str] = Field(
        default_factory=list,
        description="Suggested slide titles/outline for the report"
    )


# ============================================================================
# COMPLETE CAMPAIGN ANALYSIS
# ============================================================================

class CampaignAnalysisResult(BaseModel):
    """Complete campaign analysis result combining all agent outputs."""

    # Metadata
    campaign_id: str
    campaign_name: str
    analysis_timestamp: str = Field(..., description="ISO timestamp of analysis")

    # Vision analysis
    vision_analysis: VisionAnalysisResponse = Field(
        ...,
        description="Results from vision-based extraction"
    )

    # Reasoning analysis
    reasoning_analysis: ReasoningResponse = Field(
        ...,
        description="Strategic insights and recommendations"
    )

    # Benchmark analysis
    benchmark_analysis: Optional[BenchmarkAnalysisResponse] = Field(
        None,
        description="Benchmark comparisons"
    )

    # Visualization plan
    visualization_plan: Optional[VisualizationPlanResponse] = Field(
        None,
        description="Plan for report visualizations"
    )

    # Overall
    overall_grade: Literal["A+", "A", "A-", "B+", "B", "B-", "C+", "C", "C-", "D", "F"] = Field(
        ...,
        description="Overall campaign grade"
    )

    confidence_level: Literal["very_high", "high", "medium", "low"] = Field(
        ...,
        description="Confidence in the analysis"
    )

    # Follow-up
    suggested_next_analysis: List[str] = Field(
        default_factory=list,
        description="Suggested follow-up analyses or deep dives"
    )


# ============================================================================
# REQUEST SCHEMAS
# ============================================================================

class VisionAnalysisRequest(BaseModel):
    """Request for vision analysis."""
    image_path: str = Field(..., description="Path to dashboard screenshot")
    expected_platform: Optional[str] = Field(None, description="Expected platform if known")
    extract_charts: bool = Field(default=True, description="Whether to extract chart descriptions")
    extract_metrics: bool = Field(default=True, description="Whether to extract metrics")


class ReasoningRequest(BaseModel):
    """Request for reasoning analysis."""
    campaign_id: str
    vision_results: VisionAnalysisResponse = Field(..., description="Results from vision analysis")
    business_context: Optional[Dict[str, Any]] = Field(None, description="Business context")
    include_benchmarks: bool = Field(default=True)
    include_cross_channel: bool = Field(default=True)
