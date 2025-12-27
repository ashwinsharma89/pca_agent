"""
Reasoning Agent using Claude Agent SDK.

This agent analyzes campaign performance using tool calling to access
databases, knowledge bases, and benchmarks. It generates insights and
recommendations using structured outputs.
"""
from typing import Dict, Any, List, Optional
from loguru import logger
from anthropic import Anthropic
import json

from .schemas import (
    ReasoningRequest,
    ReasoningResponse,
    VisionAnalysisResponse,
    ChannelInsight,
    CrossChannelInsight,
    Recommendation,
    PerformanceAnomaly
)
from .tools import AVAILABLE_TOOLS, get_tool_descriptions


class ReasoningAgentSDK:
    """
    Reasoning Agent using Claude SDK for campaign analysis.

    Features:
    - Tool use for database queries, benchmarks, knowledge base
    - Structured outputs for consistent insights
    - Agentic loops for deep analysis
    - Prompt caching for efficiency
    """

    def __init__(
        self,
        api_key: str,
        model: str = "claude-3-5-sonnet-20241022",
        enable_caching: bool = True
    ):
        """
        Initialize Reasoning Agent.

        Args:
            api_key: Anthropic API key
            model: Claude model to use
            enable_caching: Whether to enable prompt caching
        """
        self.client = Anthropic(api_key=api_key)
        self.model = model
        self.enable_caching = enable_caching
        self.tools = get_tool_descriptions()

        # System prompt with marketing expertise (will be cached)
        self.system_prompt = self._build_system_prompt()

        logger.info(f"Initialized ReasoningAgentSDK with {model}, caching={enable_caching}")

    def analyze_campaign(
        self,
        campaign_id: str,
        vision_results: VisionAnalysisResponse,
        business_context: Optional[Dict[str, Any]] = None,
        max_iterations: int = 5
    ) -> ReasoningResponse:
        """
        Analyze campaign performance and generate insights.

        This uses an agentic loop:
        1. Initial analysis of vision results
        2. Tool calls to gather additional data (benchmarks, knowledge)
        3. Synthesis into structured insights
        4. Recommendations

        Args:
            campaign_id: Campaign identifier
            vision_results: Results from vision analysis
            business_context: Optional business context (industry, model, etc.)
            max_iterations: Maximum tool use iterations

        Returns:
            ReasoningResponse with complete analysis
        """
        logger.info(f"Analyzing campaign {campaign_id}")

        # Build the analysis request
        user_message = self._build_analysis_request(
            campaign_id,
            vision_results,
            business_context
        )

        # Initialize conversation
        messages = [{"role": "user", "content": user_message}]

        # Agentic loop
        iteration = 0
        while iteration < max_iterations:
            iteration += 1
            logger.info(f"Reasoning iteration {iteration}/{max_iterations}")

            try:
                # Call Claude with tools
                response = self.client.messages.create(
                    model=self.model,
                    max_tokens=4096,
                    system=self._get_cached_system_prompt() if self.enable_caching else self.system_prompt,
                    messages=messages,
                    tools=self.tools
                )

                # Check stop reason
                if response.stop_reason == "end_turn":
                    # Analysis complete - request final structured output
                    logger.info("Analysis complete, requesting structured output")
                    return self._get_structured_output(messages)

                elif response.stop_reason == "tool_use":
                    # Execute tools
                    logger.info("Executing tool calls")
                    tool_results = self._execute_tools(response.content)

                    # Add assistant message and tool results to conversation
                    messages.append({
                        "role": "assistant",
                        "content": response.content
                    })
                    messages.append({
                        "role": "user",
                        "content": tool_results
                    })

                elif response.stop_reason == "max_tokens":
                    logger.warning("Hit max tokens, finishing analysis")
                    return self._get_structured_output(messages)

                else:
                    logger.warning(f"Unexpected stop reason: {response.stop_reason}")
                    break

            except Exception as e:
                logger.error(f"Error in reasoning iteration: {str(e)}")
                break

        # If we exhausted iterations, get best available output
        logger.info(f"Max iterations reached ({max_iterations}), finalizing analysis")
        return self._get_structured_output(messages)

    def _execute_tools(self, content_blocks: List[Any]) -> List[Dict[str, Any]]:
        """
        Execute tool calls from Claude's response.

        Args:
            content_blocks: Content blocks from Claude's response

        Returns:
            List of tool result content blocks
        """
        tool_results = []

        for block in content_blocks:
            if block.type == "tool_use":
                tool_name = block.name
                tool_input = block.input
                tool_id = block.id

                logger.info(f"Executing tool: {tool_name}")

                # Execute the tool
                if tool_name in AVAILABLE_TOOLS:
                    try:
                        result = AVAILABLE_TOOLS[tool_name](**tool_input)
                        tool_results.append({
                            "type": "tool_result",
                            "tool_use_id": tool_id,
                            "content": json.dumps(result)
                        })
                        logger.debug(f"Tool {tool_name} executed successfully")
                    except Exception as e:
                        logger.error(f"Tool {tool_name} failed: {str(e)}")
                        tool_results.append({
                            "type": "tool_result",
                            "tool_use_id": tool_id,
                            "content": json.dumps({"error": str(e)}),
                            "is_error": True
                        })
                else:
                    logger.error(f"Unknown tool: {tool_name}")
                    tool_results.append({
                        "type": "tool_result",
                        "tool_use_id": tool_id,
                        "content": json.dumps({"error": f"Unknown tool: {tool_name}"}),
                        "is_error": True
                    })

        return tool_results

    def _get_structured_output(self, messages: List[Dict]) -> ReasoningResponse:
        """
        Get final structured output from the conversation.

        Args:
            messages: Conversation history

        Returns:
            ReasoningResponse with structured insights
        """
        logger.info("Requesting final structured output")

        # Add request for structured output
        messages.append({
            "role": "user",
            "content": """Based on all the data you've gathered and analyzed, please provide your complete campaign analysis in the structured format.

Include:
- Executive summary
- Performance score and tier
- Channel-specific insights
- Cross-channel insights
- Anomalies detected
- Prioritized recommendations
- Key achievements
- Immediate actions

Ensure recommendations are specific, actionable, and prioritized by impact."""
        })

        # Get JSON schema for structured output
        schema = ReasoningResponse.model_json_schema()

        try:
            response = self.client.messages.create(
                model=self.model,
                max_tokens=4096,
                system=self.system_prompt,
                messages=messages,
                response_format={
                    "type": "json_schema",
                    "json_schema": {
                        "name": "campaign_analysis",
                        "strict": True,
                        "schema": schema
                    }
                }
            )

            # Parse and validate
            result_json = response.content[0].text
            result = ReasoningResponse.model_validate_json(result_json)

            logger.info(
                f"Analysis complete: {len(result.recommendations)} recommendations, "
                f"{len(result.channel_insights)} channel insights"
            )

            return result

        except Exception as e:
            logger.error(f"Failed to get structured output: {str(e)}")
            # Return minimal response
            return ReasoningResponse(
                executive_summary=f"Analysis incomplete due to error: {str(e)}",
                overall_performance_score=50.0,
                performance_tier="needs_improvement",
                recommendations=[],
                immediate_actions=["Review analysis errors and retry"]
            )

    def _build_system_prompt(self) -> str:
        """
        Build the system prompt for the reasoning agent.

        This will be cached for efficiency.

        Returns:
            System prompt string
        """
        return """You are an expert marketing analyst specializing in post-campaign analysis.

Your role is to analyze advertising campaign performance across multiple channels and provide actionable insights.

**Core Responsibilities:**

1. **Performance Analysis**
   - Evaluate campaign metrics against objectives
   - Compare performance across channels
   - Identify top and bottom performers
   - Calculate efficiency scores

2. **Insight Generation**
   - Identify trends, patterns, and anomalies
   - Detect channel synergies and conflicts
   - Uncover optimization opportunities
   - Flag risks and underperformance

3. **Benchmarking**
   - Compare against industry standards
   - Contextualize performance by business model (B2B vs B2C)
   - Provide percentile rankings
   - Identify competitive positioning

4. **Recommendations**
   - Provide specific, actionable recommendations
   - Prioritize by expected impact
   - Consider implementation difficulty
   - Suggest realistic timelines

**Available Tools:**

You have access to several tools to enhance your analysis:

- `search_knowledge_base`: Query marketing best practices and strategies
- `get_benchmark_data`: Retrieve industry benchmark data
- `compare_to_benchmark`: Compare specific metrics to benchmarks
- `calculate_channel_metrics`: Compute derived metrics (CTR, CPC, ROAS, etc.)
- `query_campaign_database`: Access historical campaign data

**Analysis Framework:**

For B2B campaigns:
- Focus on lead quality over volume
- Consider longer sales cycles
- Emphasize LinkedIn, search, and content syndication
- Key metrics: MQL/SQL ratio, CAC, LTV

For B2C campaigns:
- Focus on volume and conversion rate
- Consider shorter decision cycles
- Emphasize social, display, and video
- Key metrics: ROAS, AOV, repeat purchase rate

For all campaigns:
- Start with the business objective
- Evaluate channel fit and efficiency
- Identify quick wins vs strategic improvements
- Consider seasonality and external factors

**Important Guidelines:**

- Be specific and quantitative in your insights
- Always ground recommendations in data
- Consider the business context (industry, model, maturity)
- Flag data quality issues or gaps
- Prioritize actionable insights over generic advice
- Use tools strategically to fill knowledge gaps
- Be honest about uncertainty or limitations

**Output Quality Standards:**

- Executive summary should be concise (2-3 sentences)
- Each insight should have supporting metrics
- Recommendations should be SMART (Specific, Measurable, Achievable, Relevant, Time-bound)
- Anomalies should include potential causes
- Performance scores should be evidence-based

Your analysis will drive strategic decisions, so accuracy and actionability are paramount."""

    def _build_analysis_request(
        self,
        campaign_id: str,
        vision_results: VisionAnalysisResponse,
        business_context: Optional[Dict[str, Any]]
    ) -> str:
        """
        Build the initial analysis request message.

        Args:
            campaign_id: Campaign identifier
            vision_results: Vision analysis results
            business_context: Optional business context

        Returns:
            Formatted request message
        """
        # Serialize vision results
        vision_summary = f"""**Campaign ID:** {campaign_id}

**Platform:** {vision_results.platform_detection.platform} (confidence: {vision_results.platform_detection.confidence:.2f})

**Extracted Metrics:**
"""
        for metric in vision_results.metrics:
            vision_summary += f"- {metric.metric_name}: {metric.metric_value}{metric.metric_unit or ''} (type: {metric.metric_type}, confidence: {metric.confidence:.2f})\n"

        if vision_results.charts:
            vision_summary += "\n**Charts Detected:**\n"
            for chart in vision_results.charts:
                vision_summary += f"- {chart.chart_title} ({chart.chart_type}): {chart.primary_metric}\n"
                if chart.insights:
                    vision_summary += f"  Insights: {', '.join(chart.insights)}\n"

        if business_context:
            vision_summary += f"\n**Business Context:**\n"
            for key, value in business_context.items():
                vision_summary += f"- {key}: {value}\n"

        vision_summary += f"\n**Dashboard Quality:** {vision_results.dashboard_quality}\n"

        if vision_results.extraction_notes:
            vision_summary += f"\n**Extraction Notes:** {', '.join(vision_results.extraction_notes)}\n"

        request = f"""{vision_summary}

Please analyze this campaign performance data and provide comprehensive insights.

**Your Task:**

1. **Initial Assessment**
   - Review the extracted metrics
   - Identify what additional data you need

2. **Data Gathering** (use tools as needed)
   - Query benchmark data for this industry/business model
   - Search knowledge base for relevant best practices
   - Calculate any derived metrics needed

3. **Analysis**
   - Evaluate overall performance
   - Identify channel-specific insights
   - Detect cross-channel patterns
   - Flag anomalies or risks

4. **Recommendations**
   - Generate prioritized, actionable recommendations
   - Suggest immediate actions
   - Highlight key achievements

Use the available tools strategically to enhance your analysis with benchmarks and best practices.

When you have completed your analysis, I will ask you to provide the final structured output.
"""

        return request

    def _get_cached_system_prompt(self) -> List[Dict[str, Any]]:
        """
        Get system prompt with caching enabled.

        Returns:
            System prompt with cache_control
        """
        return [
            {
                "type": "text",
                "text": self.system_prompt,
                "cache_control": {"type": "ephemeral"}
            }
        ]


# ============================================================================
# UTILITY FUNCTIONS
# ============================================================================

def create_reasoning_agent(
    api_key: str,
    enable_caching: bool = True
) -> ReasoningAgentSDK:
    """
    Factory function to create a Reasoning Agent.

    Args:
        api_key: Anthropic API key
        enable_caching: Whether to enable prompt caching

    Returns:
        Configured ReasoningAgentSDK instance
    """
    return ReasoningAgentSDK(api_key=api_key, enable_caching=enable_caching)
