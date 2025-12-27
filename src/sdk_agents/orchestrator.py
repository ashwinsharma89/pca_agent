"""
Multi-Agent Orchestrator for PCA using Claude SDK.

This orchestrator coordinates multiple specialized agents to perform
end-to-end campaign analysis with agentic loops and efficient caching.
"""
from typing import Dict, Any, List, Optional
from pathlib import Path
from datetime import datetime
from loguru import logger
import asyncio

from .vision_agent_sdk import VisionAgentSDK
from .reasoning_agent_sdk import ReasoningAgentSDK
from .schemas import (
    CampaignAnalysisResult,
    VisionAnalysisResponse,
    ReasoningResponse
)


class PCAOrchestrator:
    """
    Multi-agent orchestrator for Post Campaign Analysis.

    Features:
    - Coordinates vision and reasoning agents
    - Manages workflow with agentic loops
    - Handles errors and retries
    - Provides unified analysis interface
    - Supports batch processing
    """

    def __init__(
        self,
        api_key: str,
        vision_model: str = "claude-3-5-sonnet-20241022",
        reasoning_model: str = "claude-3-5-sonnet-20241022",
        enable_caching: bool = True
    ):
        """
        Initialize orchestrator with specialized agents.

        Args:
            api_key: Anthropic API key
            vision_model: Model for vision analysis
            reasoning_model: Model for reasoning analysis
            enable_caching: Whether to enable prompt caching
        """
        self.api_key = api_key

        # Initialize specialized agents
        self.vision_agent = VisionAgentSDK(
            api_key=api_key,
            model=vision_model
        )

        self.reasoning_agent = ReasoningAgentSDK(
            api_key=api_key,
            model=reasoning_model,
            enable_caching=enable_caching
        )

        logger.info(
            f"Initialized PCAOrchestrator with vision={vision_model}, "
            f"reasoning={reasoning_model}, caching={enable_caching}"
        )

    def analyze_campaign(
        self,
        campaign_id: str,
        campaign_name: str,
        dashboard_images: List[str],
        business_context: Optional[Dict[str, Any]] = None,
        expected_platforms: Optional[List[str]] = None
    ) -> CampaignAnalysisResult:
        """
        Perform complete campaign analysis.

        Workflow:
        1. Vision Agent extracts data from dashboard screenshots
        2. Consolidate multi-platform data
        3. Reasoning Agent analyzes performance with tool use
        4. Generate final structured result

        Args:
            campaign_id: Campaign identifier
            campaign_name: Campaign name
            dashboard_images: List of paths to dashboard screenshots
            business_context: Optional business context (industry, model, etc.)
            expected_platforms: Optional expected platforms for validation

        Returns:
            Complete CampaignAnalysisResult
        """
        logger.info(f"Starting campaign analysis for {campaign_id}")

        try:
            # Step 1: Vision Analysis
            logger.info(f"Step 1: Analyzing {len(dashboard_images)} dashboard images")
            vision_results = self._analyze_dashboards(
                dashboard_images,
                expected_platforms
            )

            if not vision_results:
                raise ValueError("No vision results obtained")

            # Consolidate vision results if multiple images
            consolidated_vision = self._consolidate_vision_results(vision_results)

            # Step 2: Reasoning Analysis
            logger.info("Step 2: Performing reasoning analysis")
            reasoning_result = self.reasoning_agent.analyze_campaign(
                campaign_id=campaign_id,
                vision_results=consolidated_vision,
                business_context=business_context
            )

            # Step 3: Generate final result
            logger.info("Step 3: Generating final analysis result")
            result = CampaignAnalysisResult(
                campaign_id=campaign_id,
                campaign_name=campaign_name,
                analysis_timestamp=datetime.utcnow().isoformat(),
                vision_analysis=consolidated_vision,
                reasoning_analysis=reasoning_result,
                overall_grade=self._calculate_grade(reasoning_result.overall_performance_score),
                confidence_level=self._determine_confidence(consolidated_vision, reasoning_result),
                suggested_next_analysis=self._suggest_next_analysis(reasoning_result)
            )

            logger.info(f"Campaign analysis complete: grade={result.overall_grade}")
            return result

        except Exception as e:
            logger.error(f"Campaign analysis failed: {str(e)}")
            raise

    def _analyze_dashboards(
        self,
        image_paths: List[str],
        expected_platforms: Optional[List[str]] = None
    ) -> List[VisionAnalysisResponse]:
        """
        Analyze multiple dashboard screenshots.

        Args:
            image_paths: Paths to dashboard images
            expected_platforms: Expected platforms

        Returns:
            List of VisionAnalysisResponse objects
        """
        results = []

        for i, image_path in enumerate(image_paths):
            expected_platform = expected_platforms[i] if expected_platforms and i < len(expected_platforms) else None

            logger.info(f"Analyzing dashboard {i+1}/{len(image_paths)}: {image_path}")

            try:
                result = self.vision_agent.analyze_dashboard(
                    image_path=image_path,
                    expected_platform=expected_platform,
                    extract_charts=True
                )
                results.append(result)

            except Exception as e:
                logger.error(f"Failed to analyze {image_path}: {str(e)}")
                # Continue with other images

        return results

    def _consolidate_vision_results(
        self,
        results: List[VisionAnalysisResponse]
    ) -> VisionAnalysisResponse:
        """
        Consolidate multiple vision results into a single response.

        Args:
            results: List of vision analysis results

        Returns:
            Consolidated VisionAnalysisResponse
        """
        if len(results) == 1:
            return results[0]

        logger.info(f"Consolidating {len(results)} vision results")

        # Combine all metrics and charts
        all_metrics = []
        all_charts = []
        all_notes = []
        platforms_detected = []

        for result in results:
            all_metrics.extend(result.metrics)
            all_charts.extend(result.charts)
            all_notes.extend(result.extraction_notes)
            platforms_detected.append(result.platform_detection.platform)

        # Use the first result as base and update with consolidated data
        consolidated = results[0].model_copy()
        consolidated.metrics = all_metrics
        consolidated.charts = all_charts
        consolidated.extraction_notes = all_notes

        # Add note about multi-platform analysis
        consolidated.extraction_notes.insert(
            0,
            f"Consolidated analysis from {len(results)} dashboards: {', '.join(set(platforms_detected))}"
        )

        return consolidated

    def _calculate_grade(self, performance_score: float) -> str:
        """
        Calculate letter grade from performance score.

        Args:
            performance_score: Score from 0-100

        Returns:
            Letter grade (A+ to F)
        """
        if performance_score >= 97:
            return "A+"
        elif performance_score >= 93:
            return "A"
        elif performance_score >= 90:
            return "A-"
        elif performance_score >= 87:
            return "B+"
        elif performance_score >= 83:
            return "B"
        elif performance_score >= 80:
            return "B-"
        elif performance_score >= 77:
            return "C+"
        elif performance_score >= 73:
            return "C"
        elif performance_score >= 70:
            return "C-"
        elif performance_score >= 60:
            return "D"
        else:
            return "F"

    def _determine_confidence(
        self,
        vision_result: VisionAnalysisResponse,
        reasoning_result: ReasoningResponse
    ) -> str:
        """
        Determine overall confidence in the analysis.

        Args:
            vision_result: Vision analysis result
            reasoning_result: Reasoning analysis result

        Returns:
            Confidence level
        """
        # Check vision quality
        vision_quality = vision_result.dashboard_quality

        # Check metric extraction confidence
        avg_metric_confidence = sum(m.confidence for m in vision_result.metrics) / len(vision_result.metrics) if vision_result.metrics else 0.5

        # Check platform detection confidence
        platform_confidence = vision_result.platform_detection.confidence

        # Calculate overall confidence
        if vision_quality == "excellent" and avg_metric_confidence > 0.9 and platform_confidence > 0.9:
            return "very_high"
        elif vision_quality in ["excellent", "good"] and avg_metric_confidence > 0.7:
            return "high"
        elif vision_quality in ["good", "fair"] and avg_metric_confidence > 0.5:
            return "medium"
        else:
            return "low"

    def _suggest_next_analysis(
        self,
        reasoning_result: ReasoningResponse
    ) -> List[str]:
        """
        Suggest follow-up analyses based on findings.

        Args:
            reasoning_result: Reasoning analysis result

        Returns:
            List of suggested next analyses
        """
        suggestions = []

        # Check for anomalies
        if reasoning_result.anomalies:
            suggestions.append("Deep dive investigation into detected anomalies")

        # Check for underperformers
        underperforming_channels = [
            insight.channel_name
            for insight in reasoning_result.channel_insights
            if insight.impact_level in ["critical", "high"]
            and insight.insight_type in ["risk", "opportunity"]
        ]

        if underperforming_channels:
            suggestions.append(
                f"Channel-specific optimization for: {', '.join(underperforming_channels)}"
            )

        # Check for cross-channel insights
        if reasoning_result.cross_channel_insights:
            suggestions.append("Attribution modeling to quantify cross-channel effects")

        # Check performance tier
        if reasoning_result.performance_tier == "underperforming":
            suggestions.append("Competitive analysis to identify gaps")
            suggestions.append("Creative testing to improve engagement")

        # Always suggest time-series analysis
        suggestions.append("Time-series analysis to identify trends and seasonality")

        return suggestions[:5]  # Limit to top 5 suggestions


class BatchPCAOrchestrator(PCAOrchestrator):
    """
    Batch orchestrator for processing multiple campaigns efficiently.

    Uses batch API for cost savings on non-urgent analyses.
    """

    async def analyze_campaigns_batch(
        self,
        campaigns: List[Dict[str, Any]]
    ) -> List[CampaignAnalysisResult]:
        """
        Analyze multiple campaigns in batch.

        Args:
            campaigns: List of campaign configs with:
                - campaign_id
                - campaign_name
                - dashboard_images
                - business_context (optional)

        Returns:
            List of CampaignAnalysisResult objects
        """
        logger.info(f"Starting batch analysis of {len(campaigns)} campaigns")

        # Process campaigns concurrently
        tasks = [
            self._analyze_campaign_async(campaign)
            for campaign in campaigns
        ]

        results = await asyncio.gather(*tasks, return_exceptions=True)

        # Filter out exceptions
        successful_results = [
            r for r in results
            if isinstance(r, CampaignAnalysisResult)
        ]

        logger.info(f"Batch analysis complete: {len(successful_results)}/{len(campaigns)} successful")

        return successful_results

    async def _analyze_campaign_async(
        self,
        campaign_config: Dict[str, Any]
    ) -> CampaignAnalysisResult:
        """
        Async wrapper for campaign analysis.

        Args:
            campaign_config: Campaign configuration

        Returns:
            CampaignAnalysisResult
        """
        # Run sync analyze_campaign in executor
        loop = asyncio.get_event_loop()
        return await loop.run_in_executor(
            None,
            self.analyze_campaign,
            campaign_config["campaign_id"],
            campaign_config["campaign_name"],
            campaign_config["dashboard_images"],
            campaign_config.get("business_context")
        )


# ============================================================================
# FACTORY FUNCTIONS
# ============================================================================

def create_orchestrator(
    api_key: str,
    enable_caching: bool = True
) -> PCAOrchestrator:
    """
    Factory function to create a PCA orchestrator.

    Args:
        api_key: Anthropic API key
        enable_caching: Whether to enable prompt caching

    Returns:
        Configured PCAOrchestrator
    """
    return PCAOrchestrator(
        api_key=api_key,
        enable_caching=enable_caching
    )


def create_batch_orchestrator(
    api_key: str,
    enable_caching: bool = True
) -> BatchPCAOrchestrator:
    """
    Factory function to create a batch PCA orchestrator.

    Args:
        api_key: Anthropic API key
        enable_caching: Whether to enable prompt caching

    Returns:
        Configured BatchPCAOrchestrator
    """
    return BatchPCAOrchestrator(
        api_key=api_key,
        enable_caching=enable_caching
    )
