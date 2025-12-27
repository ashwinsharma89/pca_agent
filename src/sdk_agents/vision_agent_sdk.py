"""
Vision Agent using Claude Agent SDK.

This agent uses Claude's native vision capabilities with structured outputs
for extracting data from campaign dashboard screenshots.
"""
import base64
from pathlib import Path
from typing import Optional, Dict, Any
from loguru import logger
import anthropic
from anthropic import Anthropic

from .schemas import (
    VisionAnalysisRequest,
    VisionAnalysisResponse,
    MetricExtraction,
    ChartDescription,
    PlatformDetection,
    DateRangeExtraction
)


class VisionAgentSDK:
    """
    Vision Agent using Claude SDK for dashboard screenshot analysis.

    Features:
    - Native vision API support
    - Structured outputs with JSON schema
    - Automatic validation
    - High-quality metric and chart extraction
    """

    def __init__(
        self,
        api_key: str,
        model: str = "claude-3-5-sonnet-20241022"
    ):
        """
        Initialize Vision Agent with SDK.

        Args:
            api_key: Anthropic API key
            model: Claude model to use (must support vision)
        """
        self.client = Anthropic(api_key=api_key)
        self.model = model
        logger.info(f"Initialized VisionAgentSDK with {model}")

    def analyze_dashboard(
        self,
        image_path: str,
        expected_platform: Optional[str] = None,
        extract_charts: bool = True
    ) -> VisionAnalysisResponse:
        """
        Analyze a dashboard screenshot and extract all data.

        Args:
            image_path: Path to the dashboard screenshot
            expected_platform: Expected platform if known (for validation)
            extract_charts: Whether to extract chart descriptions

        Returns:
            VisionAnalysisResponse with structured extraction results
        """
        logger.info(f"Analyzing dashboard from {image_path}")

        # Load and encode image
        image_data = self._load_image(image_path)

        # Build the analysis prompt
        prompt = self._build_analysis_prompt(expected_platform, extract_charts)

        # Get JSON schema for structured output
        schema = VisionAnalysisResponse.model_json_schema()

        try:
            # Call Claude with vision and structured output
            response = self.client.messages.create(
                model=self.model,
                max_tokens=4096,
                messages=[
                    {
                        "role": "user",
                        "content": [
                            {
                                "type": "image",
                                "source": {
                                    "type": "base64",
                                    "media_type": "image/png",
                                    "data": image_data
                                }
                            },
                            {
                                "type": "text",
                                "text": prompt
                            }
                        ]
                    }
                ],
                # Enable structured outputs
                response_format={
                    "type": "json_schema",
                    "json_schema": {
                        "name": "vision_analysis",
                        "strict": True,
                        "schema": schema
                    }
                }
            )

            # Extract and validate response
            result_json = response.content[0].text
            result = VisionAnalysisResponse.model_validate_json(result_json)

            logger.info(
                f"Extraction complete: {len(result.metrics)} metrics, "
                f"{len(result.charts)} charts, "
                f"platform={result.platform_detection.platform}"
            )

            return result

        except Exception as e:
            logger.error(f"Vision analysis failed: {str(e)}")
            # Return a minimal response with error noted
            return VisionAnalysisResponse(
                platform_detection=PlatformDetection(
                    platform="unknown",
                    confidence=0.0,
                    detected_features=[]
                ),
                dashboard_quality="poor",
                extraction_notes=[f"Analysis failed: {str(e)}"],
                recommended_actions=["Please check the image quality and try again"]
            )

    def _load_image(self, image_path: str) -> str:
        """
        Load image and encode as base64.

        Args:
            image_path: Path to image file

        Returns:
            Base64 encoded image data
        """
        path = Path(image_path)

        if not path.exists():
            raise FileNotFoundError(f"Image not found: {image_path}")

        # Read and encode
        with open(path, "rb") as f:
            image_bytes = f.read()

        return base64.b64encode(image_bytes).decode("utf-8")

    def _build_analysis_prompt(
        self,
        expected_platform: Optional[str],
        extract_charts: bool
    ) -> str:
        """
        Build the analysis prompt for the vision model.

        Args:
            expected_platform: Expected platform for validation
            extract_charts: Whether to extract chart descriptions

        Returns:
            Formatted prompt string
        """
        prompt = """You are an expert at analyzing advertising campaign dashboards.

Your task is to extract structured data from this dashboard screenshot.

**Analysis Requirements:**

1. **Platform Detection**
   - Identify which advertising platform this dashboard is from
   - Look for logos, UI elements, color schemes, and layout patterns
   - Supported platforms: google_ads, meta_ads, linkedin_ads, snapchat_ads, dv360, cm360, tiktok_ads, twitter_ads
   - Provide confidence score and list detected features

2. **Metric Extraction**
   - Extract ALL visible numeric metrics (impressions, clicks, CTR, CPC, conversions, spend, etc.)
   - For each metric, provide:
     * Exact metric name as shown
     * Numeric value
     * Unit (%, $, count, etc.)
     * Type (count, rate, currency, percentage, duration)
     * Confidence in extraction (0-1)
     * Location in the image

3. **Date Range**
   - Extract the campaign date range if visible
   - Parse dates into ISO format (YYYY-MM-DD)
   - Include the original display text

4. **Campaign Name**
   - Extract campaign name or title if visible
"""

        if extract_charts:
            prompt += """
5. **Chart Analysis**
   - Identify all charts and visualizations
   - For each chart:
     * Type (line, bar, pie, etc.)
     * Title
     * Primary metric shown
     * Visual insights (trends, spikes, anomalies)
     * Notable features
"""

        if expected_platform:
            prompt += f"""
**Expected Platform:** {expected_platform}
If the detected platform differs from this, note it in extraction_notes.
"""

        prompt += """
**Quality Assessment:**
- Rate the dashboard quality (excellent, good, fair, poor)
- Note any issues: blurry text, cut-off sections, overlapping elements, etc.
- Suggest actions if quality is poor

**Important Guidelines:**
- Only extract metrics you can read clearly
- If uncertain about a value, note lower confidence
- Do not hallucinate data - if something isn't visible, omit it
- Provide actionable notes about extraction quality
- Be specific about locations to help validate extractions

Provide the complete analysis in the structured format specified.
"""

        return prompt

    async def analyze_dashboard_async(
        self,
        image_path: str,
        expected_platform: Optional[str] = None,
        extract_charts: bool = True
    ) -> VisionAnalysisResponse:
        """
        Async version of analyze_dashboard.

        Args:
            image_path: Path to the dashboard screenshot
            expected_platform: Expected platform if known
            extract_charts: Whether to extract chart descriptions

        Returns:
            VisionAnalysisResponse with structured extraction results
        """
        # For now, just call the sync version
        # In production, use AsyncAnthropic client
        return self.analyze_dashboard(image_path, expected_platform, extract_charts)


class BatchVisionAnalyzer:
    """
    Batch analyzer for processing multiple dashboard screenshots efficiently.

    Uses Claude's batch API for cost savings (50% discount) on non-urgent analyses.
    """

    def __init__(self, api_key: str, model: str = "claude-3-5-sonnet-20241022"):
        """
        Initialize batch analyzer.

        Args:
            api_key: Anthropic API key
            model: Claude model to use
        """
        self.client = Anthropic(api_key=api_key)
        self.model = model
        logger.info("Initialized BatchVisionAnalyzer")

    def submit_batch(
        self,
        image_paths: list[str],
        expected_platforms: Optional[list[Optional[str]]] = None
    ) -> str:
        """
        Submit a batch of dashboard screenshots for analysis.

        Args:
            image_paths: List of paths to dashboard screenshots
            expected_platforms: Optional list of expected platforms

        Returns:
            Batch ID for tracking
        """
        logger.info(f"Submitting batch of {len(image_paths)} dashboards")

        # TODO: Implement batch API submission
        # This requires creating a batch request file and submitting via API

        batch_id = "batch_placeholder"
        logger.info(f"Batch submitted: {batch_id}")

        return batch_id

    def get_batch_results(self, batch_id: str) -> list[VisionAnalysisResponse]:
        """
        Retrieve results for a submitted batch.

        Args:
            batch_id: Batch identifier

        Returns:
            List of VisionAnalysisResponse objects
        """
        logger.info(f"Retrieving results for batch {batch_id}")

        # TODO: Implement batch results retrieval

        return []


# ============================================================================
# UTILITY FUNCTIONS
# ============================================================================

def create_vision_agent(api_key: str) -> VisionAgentSDK:
    """
    Factory function to create a Vision Agent.

    Args:
        api_key: Anthropic API key

    Returns:
        Configured VisionAgentSDK instance
    """
    return VisionAgentSDK(api_key=api_key)
