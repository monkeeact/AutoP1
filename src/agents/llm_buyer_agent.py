"""LLM-Enhanced Buyer Agent with Claude Integration"""

from typing import Dict, Any, List, Optional
from datetime import datetime
import json
import os
from loguru import logger

try:
    from anthropic import Anthropic
    ANTHROPIC_AVAILABLE = True
except ImportError:
    ANTHROPIC_AVAILABLE = False
    logger.warning("Anthropic library not available. Install with: pip install anthropic")

from .buyer_agent import BuyerAgent
from .base_agent import AgentConfig


class LLMBuyerAgent(BuyerAgent):
    """
    Enhanced Buyer Agent with LLM reasoning capabilities.
    Uses Claude for natural language understanding and decision-making.
    """

    def __init__(self, config: AgentConfig, knowledge_graph: Any):
        super().__init__(config, knowledge_graph)

        if ANTHROPIC_AVAILABLE:
            api_key = os.getenv("ANTHROPIC_API_KEY")
            if api_key:
                self.anthropic = Anthropic(api_key=api_key)
                self.use_llm = True
                logger.info("LLM-enhanced buyer agent initialized with Claude")
            else:
                self.use_llm = False
                logger.warning("ANTHROPIC_API_KEY not set, falling back to rule-based reasoning")
        else:
            self.use_llm = False

    async def reason(self, observations: Dict[str, Any]) -> Dict[str, Any]:
        """
        Enhanced reasoning with LLM integration.
        Falls back to parent class reasoning if LLM is unavailable.
        """
        if not self.use_llm:
            return await super().reason(observations)

        requirement = observations.get("requirement", {})
        suppliers = observations.get("available_suppliers", [])

        if not suppliers:
            return {
                "should_stop": True,
                "decision": "no_suppliers_found",
                "message": "No suitable suppliers found for this requirement",
            }

        # Prepare context for LLM
        context = self._prepare_llm_context(requirement, suppliers)

        # Define tools for function calling
        tools = self._define_tools()

        try:
            # Call Claude with tools
            response = self.anthropic.messages.create(
                model=self.config.model,
                max_tokens=4096,
                temperature=self.config.temperature,
                tools=tools,
                messages=[{
                    "role": "user",
                    "content": f"""You are an autonomous procurement buyer agent with expertise in supplier evaluation and purchasing decisions.

**Current Situation:**
{context}

**Your Task:**
Analyze the requirement and available suppliers, then:
1. Evaluate each supplier against the requirement criteria
2. Consider price, quality, reliability, delivery time, and risk factors
3. Select the best supplier
4. Explain your reasoning clearly

Use the provided tools to help with your analysis.
Provide a structured decision with clear justification."""
                }]
            )

            # Process response and tool calls
            reasoning = await self._process_llm_response(response, requirement, suppliers)

            logger.info(f"LLM reasoning completed: {reasoning.get('decision')}")
            return reasoning

        except Exception as e:
            logger.error(f"LLM reasoning failed, falling back to rule-based: {e}")
            return await super().reason(observations)

    def _prepare_llm_context(
        self,
        requirement: Dict[str, Any],
        suppliers: List[Dict[str, Any]]
    ) -> str:
        """Prepare structured context for LLM"""
        context = f"""
**Procurement Requirement:**
- Category: {requirement.get('category')}
- Quantity: {requirement.get('quantity')}
- Budget: ${requirement.get('budget', 0):,.2f}
- Required By: {requirement.get('required_by')}
- Description: {requirement.get('description')}

**Available Suppliers ({len(suppliers)}):**
"""

        for i, supplier in enumerate(suppliers, 1):
            props = supplier.get("properties", {})
            context += f"""
{i}. {props.get('name', 'Unknown')}
   - Location: {props.get('location')}
   - Rating: {props.get('rating', 0)}/5.0
   - Reliability Score: {props.get('reliability_score', 0)*100:.0f}%
   - Lead Time: {props.get('lead_time_days', 0)} days
   - Certifications: {', '.join(props.get('certifications', []))}
   - Categories: {', '.join(props.get('tags', []))}
"""

        return context

    def _define_tools(self) -> List[Dict[str, Any]]:
        """Define tools available to the LLM"""
        return [
            {
                "name": "evaluate_supplier_score",
                "description": "Calculate a comprehensive score for a supplier based on multiple criteria. Returns a numerical score between 0 and 1.",
                "input_schema": {
                    "type": "object",
                    "properties": {
                        "supplier_name": {
                            "type": "string",
                            "description": "Name of the supplier to evaluate"
                        },
                        "criteria": {
                            "type": "object",
                            "description": "Criteria to evaluate (rating, reliability, lead_time, price)",
                        }
                    },
                    "required": ["supplier_name"]
                }
            },
            {
                "name": "compare_suppliers",
                "description": "Compare multiple suppliers side-by-side on key metrics",
                "input_schema": {
                    "type": "object",
                    "properties": {
                        "supplier_names": {
                            "type": "array",
                            "items": {"type": "string"},
                            "description": "List of supplier names to compare"
                        },
                        "comparison_criteria": {
                            "type": "array",
                            "items": {"type": "string"},
                            "description": "Criteria to compare (e.g., ['price', 'quality', 'delivery'])"
                        }
                    },
                    "required": ["supplier_names"]
                }
            },
            {
                "name": "check_requirement_match",
                "description": "Check if a supplier can meet the requirement specifications",
                "input_schema": {
                    "type": "object",
                    "properties": {
                        "supplier_name": {
                            "type": "string",
                            "description": "Name of the supplier to check"
                        },
                        "requirement_specs": {
                            "type": "object",
                            "description": "Requirement specifications to match against"
                        }
                    },
                    "required": ["supplier_name"]
                }
            }
        ]

    async def _process_llm_response(
        self,
        response: Any,
        requirement: Dict[str, Any],
        suppliers: List[Dict[str, Any]]
    ) -> Dict[str, Any]:
        """Process LLM response and execute any tool calls"""

        # Extract text and tool use from response
        reasoning_text = ""
        tool_results = []

        for content in response.content:
            if content.type == "text":
                reasoning_text = content.text
            elif content.type == "tool_use":
                # Execute the tool
                tool_result = await self._execute_tool(content.name, content.input, suppliers)
                tool_results.append(tool_result)

        # If tools were used, make a second call to get final decision
        if tool_results:
            logger.info(f"Tools executed: {len(tool_results)} results")

        # Parse reasoning to extract decision
        # For simplicity, use the parent class's scoring logic to select supplier
        supplier_scores = []
        for supplier in suppliers:
            props = supplier["properties"]
            score = self._calculate_supplier_score(
                supplier=props,
                requirement=requirement,
            )
            supplier_scores.append({
                "supplier_id": supplier["id"],
                "supplier_name": props.get("name"),
                "score": score,
            })

        supplier_scores.sort(key=lambda x: x["score"], reverse=True)
        best_supplier = supplier_scores[0] if supplier_scores else None

        return {
            "should_stop": False,
            "decision": "create_purchase_order",
            "selected_supplier": best_supplier,
            "all_evaluations": supplier_scores,
            "llm_reasoning": reasoning_text,
            "tool_results": tool_results,
            "reasoning": f"LLM Analysis:\n{reasoning_text}\n\nSelected: {best_supplier['supplier_name']} (Score: {best_supplier['score']:.3f})",
            "actions": {
                "type": "create_po",
                "supplier_id": best_supplier["supplier_id"] if best_supplier else None,
                "requirement": requirement,
            }
        }

    async def _execute_tool(
        self,
        tool_name: str,
        tool_input: Dict[str, Any],
        suppliers: List[Dict[str, Any]]
    ) -> Dict[str, Any]:
        """Execute a tool call from the LLM"""

        if tool_name == "evaluate_supplier_score":
            supplier_name = tool_input.get("supplier_name")
            supplier = next(
                (s for s in suppliers if s["properties"].get("name") == supplier_name),
                None
            )
            if supplier:
                score = self._calculate_supplier_score(
                    supplier=supplier["properties"],
                    requirement=tool_input.get("criteria", {}),
                )
                return {
                    "tool": tool_name,
                    "supplier": supplier_name,
                    "score": score,
                }

        elif tool_name == "compare_suppliers":
            supplier_names = tool_input.get("supplier_names", [])
            comparison = []
            for name in supplier_names:
                supplier = next(
                    (s for s in suppliers if s["properties"].get("name") == name),
                    None
                )
                if supplier:
                    props = supplier["properties"]
                    comparison.append({
                        "name": name,
                        "rating": props.get("rating"),
                        "reliability": props.get("reliability_score"),
                        "lead_time": props.get("lead_time_days"),
                    })
            return {
                "tool": tool_name,
                "comparison": comparison,
            }

        elif tool_name == "check_requirement_match":
            supplier_name = tool_input.get("supplier_name")
            supplier = next(
                (s for s in suppliers if s["properties"].get("name") == supplier_name),
                None
            )
            if supplier:
                props = supplier["properties"]
                # Simple matching logic
                match_score = props.get("rating", 0) / 5.0
                return {
                    "tool": tool_name,
                    "supplier": supplier_name,
                    "can_fulfill": match_score > 0.6,
                    "match_score": match_score,
                }

        return {"tool": tool_name, "result": "not_implemented"}
