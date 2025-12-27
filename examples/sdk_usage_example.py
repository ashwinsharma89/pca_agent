"""
Example usage of the SDK-based PCA agents.

This demonstrates how to use the new Claude Agent SDK-based system
for campaign analysis.
"""
import os
import sys
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from src.sdk_agents.orchestrator import create_orchestrator
from src.sdk_agents.vision_agent_sdk import VisionAgentSDK
from src.sdk_agents.reasoning_agent_sdk import ReasoningAgentSDK
from loguru import logger


def example_1_simple_analysis():
    """
    Example 1: Simple campaign analysis with a single dashboard.
    """
    print("\n" + "="*80)
    print("EXAMPLE 1: Simple Campaign Analysis")
    print("="*80 + "\n")

    # Get API key
    api_key = os.getenv("ANTHROPIC_API_KEY")
    if not api_key:
        print("ERROR: ANTHROPIC_API_KEY environment variable not set")
        return

    # Create orchestrator
    orchestrator = create_orchestrator(api_key=api_key, enable_caching=True)

    # Define campaign
    campaign_id = "Q4-2024-001"
    campaign_name = "Q4 Holiday Campaign"
    dashboard_images = [
        "/home/user/pca_agent/data/example_dashboard.png"  # Replace with actual path
    ]
    business_context = {
        "industry": "E-commerce",
        "business_model": "B2C",
        "campaign_objective": "conversions"
    }

    # Run analysis
    try:
        result = orchestrator.analyze_campaign(
            campaign_id=campaign_id,
            campaign_name=campaign_name,
            dashboard_images=dashboard_images,
            business_context=business_context
        )

        # Display results
        print(f"Campaign: {result.campaign_name} ({result.campaign_id})")
        print(f"Overall Grade: {result.overall_grade}")
        print(f"Confidence: {result.confidence_level}")
        print(f"\nExecutive Summary:")
        print(result.reasoning_analysis.executive_summary)
        print(f"\nPerformance Score: {result.reasoning_analysis.overall_performance_score:.1f}/100")
        print(f"Performance Tier: {result.reasoning_analysis.performance_tier}")

        print(f"\n--- Top Recommendations ---")
        for i, rec in enumerate(result.reasoning_analysis.recommendations[:3], 1):
            print(f"{i}. [{rec.priority}] {rec.title}")
            print(f"   {rec.description}")
            print(f"   Expected Impact: {rec.expected_impact}")
            print()

        print(f"\n--- Immediate Actions ---")
        for action in result.reasoning_analysis.immediate_actions:
            print(f"• {action}")

    except Exception as e:
        print(f"Analysis failed: {str(e)}")


def example_2_vision_only():
    """
    Example 2: Using Vision Agent standalone for dashboard extraction.
    """
    print("\n" + "="*80)
    print("EXAMPLE 2: Vision Agent Standalone")
    print("="*80 + "\n")

    api_key = os.getenv("ANTHROPIC_API_KEY")
    if not api_key:
        print("ERROR: ANTHROPIC_API_KEY environment variable not set")
        return

    # Create vision agent
    vision_agent = VisionAgentSDK(api_key=api_key)

    # Analyze dashboard
    image_path = "/home/user/pca_agent/data/example_dashboard.png"  # Replace

    try:
        result = vision_agent.analyze_dashboard(
            image_path=image_path,
            expected_platform="google_ads",
            extract_charts=True
        )

        print(f"Platform Detected: {result.platform_detection.platform}")
        print(f"Confidence: {result.platform_detection.confidence:.2f}")
        print(f"Dashboard Quality: {result.dashboard_quality}")

        print(f"\n--- Extracted Metrics ({len(result.metrics)}) ---")
        for metric in result.metrics[:10]:  # Show first 10
            print(f"• {metric.metric_name}: {metric.metric_value}{metric.metric_unit or ''}")
            print(f"  Type: {metric.metric_type}, Confidence: {metric.confidence:.2f}")

        print(f"\n--- Detected Charts ({len(result.charts)}) ---")
        for chart in result.charts:
            print(f"• {chart.chart_title} ({chart.chart_type})")
            print(f"  Primary Metric: {chart.primary_metric}")
            if chart.insights:
                print(f"  Insights: {', '.join(chart.insights[:2])}")

        if result.extraction_notes:
            print(f"\n--- Extraction Notes ---")
            for note in result.extraction_notes:
                print(f"• {note}")

    except Exception as e:
        print(f"Vision analysis failed: {str(e)}")


def example_3_reasoning_with_tools():
    """
    Example 3: Using Reasoning Agent with tool calling.
    """
    print("\n" + "="*80)
    print("EXAMPLE 3: Reasoning Agent with Tool Use")
    print("="*80 + "\n")

    api_key = os.getenv("ANTHROPIC_API_KEY")
    if not api_key:
        print("ERROR: ANTHROPIC_API_KEY environment variable not set")
        return

    # Create reasoning agent
    reasoning_agent = ReasoningAgentSDK(
        api_key=api_key,
        enable_caching=True
    )

    # Create mock vision results
    # In production, this would come from VisionAgent
    from src.sdk_agents.schemas import (
        VisionAnalysisResponse,
        PlatformDetection,
        MetricExtraction
    )

    mock_vision_results = VisionAnalysisResponse(
        platform_detection=PlatformDetection(
            platform="google_ads",
            confidence=0.95,
            detected_features=["Google Ads logo", "Campaign Manager UI"]
        ),
        dashboard_quality="good",
        metrics=[
            MetricExtraction(
                metric_name="Impressions",
                metric_value=125000,
                metric_unit="",
                metric_type="count",
                confidence=0.98,
                location="top summary card"
            ),
            MetricExtraction(
                metric_name="Clicks",
                metric_value=3750,
                metric_unit="",
                metric_type="count",
                confidence=0.98,
                location="top summary card"
            ),
            MetricExtraction(
                metric_name="CTR",
                metric_value=3.0,
                metric_unit="%",
                metric_type="percentage",
                confidence=0.95,
                location="top summary card"
            ),
            MetricExtraction(
                metric_name="Spend",
                metric_value=5600,
                metric_unit="$",
                metric_type="currency",
                confidence=0.98,
                location="top summary card"
            ),
            MetricExtraction(
                metric_name="Conversions",
                metric_value=112,
                metric_unit="",
                metric_type="count",
                confidence=0.95,
                location="conversions column"
            )
        ],
        extraction_notes=["High quality dashboard screenshot"]
    )

    business_context = {
        "industry": "SaaS",
        "business_model": "B2B",
        "target_audience": "Enterprise"
    }

    try:
        result = reasoning_agent.analyze_campaign(
            campaign_id="DEMO-001",
            vision_results=mock_vision_results,
            business_context=business_context,
            max_iterations=5
        )

        print(f"Analysis Complete!")
        print(f"\nPerformance Score: {result.overall_performance_score:.1f}/100")
        print(f"Performance Tier: {result.performance_tier}")

        print(f"\n--- Channel Insights ({len(result.channel_insights)}) ---")
        for insight in result.channel_insights:
            print(f"• [{insight.impact_level}] {insight.title}")
            print(f"  {insight.description}")

        print(f"\n--- Recommendations ({len(result.recommendations)}) ---")
        for rec in result.recommendations[:5]:
            print(f"• [{rec.priority}] {rec.title}")
            print(f"  Category: {rec.category}")
            print(f"  Difficulty: {rec.implementation_difficulty}")

    except Exception as e:
        print(f"Reasoning analysis failed: {str(e)}")


def example_4_multi_platform():
    """
    Example 4: Analyzing multi-platform campaign with multiple dashboards.
    """
    print("\n" + "="*80)
    print("EXAMPLE 4: Multi-Platform Campaign Analysis")
    print("="*80 + "\n")

    api_key = os.getenv("ANTHROPIC_API_KEY")
    if not api_key:
        print("ERROR: ANTHROPIC_API_KEY environment variable not set")
        return

    orchestrator = create_orchestrator(api_key=api_key)

    # Multiple dashboards from different platforms
    campaign_id = "Q4-2024-MULTI"
    campaign_name = "Q4 Multi-Channel Campaign"
    dashboard_images = [
        "/home/user/pca_agent/data/google_ads_dashboard.png",
        "/home/user/pca_agent/data/meta_ads_dashboard.png",
        "/home/user/pca_agent/data/linkedin_ads_dashboard.png"
    ]
    expected_platforms = ["google_ads", "meta_ads", "linkedin_ads"]
    business_context = {
        "industry": "SaaS",
        "business_model": "B2B",
        "campaign_objective": "lead_generation",
        "target_cac": 150
    }

    try:
        result = orchestrator.analyze_campaign(
            campaign_id=campaign_id,
            campaign_name=campaign_name,
            dashboard_images=dashboard_images,
            business_context=business_context,
            expected_platforms=expected_platforms
        )

        print(f"Multi-Platform Analysis Complete!")
        print(f"Grade: {result.overall_grade}")

        print(f"\n--- Cross-Channel Insights ---")
        for insight in result.reasoning_analysis.cross_channel_insights:
            print(f"• [{insight.insight_type}] {insight.title}")
            print(f"  Channels: {', '.join(insight.involved_channels)}")
            print(f"  Impact Score: {insight.impact_score:.1f}/10")
            print(f"  {insight.description}")
            print()

        print(f"\n--- Suggested Next Analyses ---")
        for suggestion in result.suggested_next_analysis:
            print(f"• {suggestion}")

    except Exception as e:
        print(f"Multi-platform analysis failed: {str(e)}")


def main():
    """Run all examples."""
    print("\n" + "="*80)
    print("Claude Agent SDK - PCA System Examples")
    print("="*80)

    # Check API key
    if not os.getenv("ANTHROPIC_API_KEY"):
        print("\nERROR: Please set ANTHROPIC_API_KEY environment variable")
        print("export ANTHROPIC_API_KEY='your-api-key'")
        return

    # Run examples
    # Note: Uncomment the examples you want to run

    # example_1_simple_analysis()
    # example_2_vision_only()
    example_3_reasoning_with_tools()  # This one works without actual images
    # example_4_multi_platform()

    print("\n" + "="*80)
    print("Examples Complete!")
    print("="*80 + "\n")


if __name__ == "__main__":
    main()
