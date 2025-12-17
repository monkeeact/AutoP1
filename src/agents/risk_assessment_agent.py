"""Risk Assessment Agent"""

from typing import Dict, Any, List, Optional
from datetime import datetime, timedelta
from loguru import logger
import random

from .base_agent import BaseAgent, AgentConfig


class RiskAssessmentAgent(BaseAgent):
    """
    Risk Assessment Agent that evaluates supplier and financial risks.

    Responsibilities:
    - Assess supplier risk profiles
    - Evaluate financial risks
    - Identify supply chain vulnerabilities
    - Generate risk scores and reports
    - Recommend risk mitigation strategies
    """

    async def perceive(self, context: Dict[str, Any]) -> Dict[str, Any]:
        """
        Perceive risk factors in the procurement environment.
        """
        supplier_id = context.get("supplier_id")
        assessment_type = context.get("assessment_type", "comprehensive")

        observations = {
            "supplier_id": supplier_id,
            "assessment_type": assessment_type,
            "timestamp": datetime.utcnow(),
        }

        if supplier_id:
            # Get supplier information
            supplier = self.knowledge_graph.get_node(supplier_id)
            observations["supplier"] = supplier

            # Get supplier performance history
            performance = self.knowledge_graph.get_supplier_performance(supplier_id)
            observations["performance"] = performance

            # Get contracts
            # This would query actual contract data
            observations["active_contracts"] = []

            # Get alternative suppliers
            alternatives = self.knowledge_graph.find_alternative_suppliers(supplier_id)
            observations["alternative_suppliers"] = alternatives

            logger.info(
                f"Risk assessment agent perceived data for supplier {supplier_id}"
            )

        return observations

    async def reason(self, observations: Dict[str, Any]) -> Dict[str, Any]:
        """
        Analyze risks and calculate risk scores.
        """
        supplier = observations.get("supplier", {})
        performance = observations.get("performance", {})

        if not supplier:
            return {
                "should_stop": True,
                "decision": "insufficient_data",
                "message": "Insufficient data for risk assessment",
            }

        # Calculate various risk scores
        risk_assessment = self._calculate_risk_scores(
            supplier=supplier.get("properties", {}),
            performance=performance,
            alternatives=observations.get("alternative_suppliers", []),
        )

        # Identify specific risks
        identified_risks = self._identify_risks(
            supplier.get("properties", {}),
            performance,
            risk_assessment,
        )

        # Generate mitigation strategies
        mitigation_strategies = self._generate_mitigation_strategies(
            identified_risks
        )

        reasoning = {
            "should_stop": False,
            "decision": "generate_risk_report",
            "risk_assessment": risk_assessment,
            "identified_risks": identified_risks,
            "mitigation_strategies": mitigation_strategies,
            "actions": {
                "type": "create_risk_report",
                "data": {
                    "risk_assessment": risk_assessment,
                    "identified_risks": identified_risks,
                    "mitigation_strategies": mitigation_strategies,
                }
            }
        }

        logger.info(
            f"Risk assessment completed with overall risk level: "
            f"{risk_assessment['overall_risk_level']}"
        )

        return reasoning

    async def act(self, actions: Dict[str, Any]) -> Dict[str, Any]:
        """
        Generate and store risk assessment reports.
        """
        action_type = actions.get("type")

        if action_type == "create_risk_report":
            data = actions.get("data", {})

            report = {
                "report_id": f"RISK-{datetime.utcnow().strftime('%Y%m%d-%H%M%S')}",
                "generated_at": datetime.utcnow(),
                "risk_assessment": data.get("risk_assessment"),
                "identified_risks": data.get("identified_risks"),
                "mitigation_strategies": data.get("mitigation_strategies"),
                "recommendations": self._generate_recommendations(data),
            }

            logger.info(f"Risk assessment report generated: {report['report_id']}")

            return {
                "task_complete": True,
                "report": report,
                "status": "success",
            }

        return {
            "task_complete": False,
            "status": "unknown_action",
        }

    def _calculate_risk_scores(
        self,
        supplier: Dict[str, Any],
        performance: Dict[str, Any],
        alternatives: List[Dict[str, Any]],
    ) -> Dict[str, Any]:
        """
        Calculate comprehensive risk scores using multiple factors.
        """
        # Financial risk score (0-1, higher = more risk)
        reliability = supplier.get("reliability_score", 0.5)
        financial_risk = 1 - reliability

        # Performance risk
        rating = supplier.get("rating", 3.0)
        performance_risk = 1 - (rating / 5.0)

        # Concentration risk (dependency on single supplier)
        total_orders = performance.get("total_orders", 0)
        concentration_risk = min(1.0, total_orders / 100) if total_orders > 0 else 0.5

        # Alternative availability risk
        alt_count = len(alternatives)
        availability_risk = 1.0 if alt_count == 0 else max(0.1, 1.0 - (alt_count / 5))

        # Geographic risk (simplified)
        location = supplier.get("location", "")
        geographic_risk = 0.3  # Default moderate risk

        # Compliance risk
        certifications = supplier.get("certifications", [])
        compliance_risk = 0.2 if len(certifications) >= 2 else 0.5

        # Weighted overall risk
        weights = {
            "financial": 0.25,
            "performance": 0.20,
            "concentration": 0.15,
            "availability": 0.20,
            "geographic": 0.10,
            "compliance": 0.10,
        }

        overall_risk = (
            weights["financial"] * financial_risk +
            weights["performance"] * performance_risk +
            weights["concentration"] * concentration_risk +
            weights["availability"] * availability_risk +
            weights["geographic"] * geographic_risk +
            weights["compliance"] * compliance_risk
        )

        # Determine risk level
        if overall_risk < 0.3:
            risk_level = "low"
        elif overall_risk < 0.6:
            risk_level = "medium"
        else:
            risk_level = "high"

        return {
            "overall_risk_score": round(overall_risk, 3),
            "overall_risk_level": risk_level,
            "breakdown": {
                "financial_risk": round(financial_risk, 3),
                "performance_risk": round(performance_risk, 3),
                "concentration_risk": round(concentration_risk, 3),
                "availability_risk": round(availability_risk, 3),
                "geographic_risk": round(geographic_risk, 3),
                "compliance_risk": round(compliance_risk, 3),
            }
        }

    def _identify_risks(
        self,
        supplier: Dict[str, Any],
        performance: Dict[str, Any],
        risk_assessment: Dict[str, Any],
    ) -> List[Dict[str, Any]]:
        """
        Identify specific risk factors.
        """
        risks = []

        breakdown = risk_assessment.get("breakdown", {})

        # Check each risk category
        if breakdown.get("financial_risk", 0) > 0.6:
            risks.append({
                "category": "financial",
                "severity": "high",
                "description": "Supplier has low reliability score indicating financial instability",
                "impact": "potential_delivery_failure",
            })

        if breakdown.get("performance_risk", 0) > 0.5:
            risks.append({
                "category": "performance",
                "severity": "medium",
                "description": "Supplier has below-average performance rating",
                "impact": "quality_issues",
            })

        if breakdown.get("availability_risk", 0) > 0.7:
            risks.append({
                "category": "availability",
                "severity": "high",
                "description": "Limited alternative suppliers available",
                "impact": "supply_chain_vulnerability",
            })

        if breakdown.get("compliance_risk", 0) > 0.4:
            risks.append({
                "category": "compliance",
                "severity": "medium",
                "description": "Supplier lacks key certifications",
                "impact": "regulatory_compliance_issues",
            })

        # Lead time risk
        lead_time = supplier.get("lead_time_days", 0)
        if lead_time > 30:
            risks.append({
                "category": "operational",
                "severity": "medium",
                "description": f"Long lead time of {lead_time} days",
                "impact": "delayed_deliveries",
            })

        return risks

    def _generate_mitigation_strategies(
        self,
        identified_risks: List[Dict[str, Any]],
    ) -> List[Dict[str, Any]]:
        """
        Generate strategies to mitigate identified risks.
        """
        strategies = []

        for risk in identified_risks:
            category = risk.get("category")
            severity = risk.get("severity")

            if category == "financial":
                strategies.append({
                    "risk_category": category,
                    "strategy": "diversification",
                    "actions": [
                        "Identify and qualify alternative suppliers",
                        "Split orders across multiple suppliers",
                        "Implement supplier financial monitoring",
                    ],
                    "priority": "high" if severity == "high" else "medium",
                })

            elif category == "performance":
                strategies.append({
                    "risk_category": category,
                    "strategy": "quality_assurance",
                    "actions": [
                        "Implement stricter quality checks",
                        "Request performance improvement plan",
                        "Consider supplier development program",
                    ],
                    "priority": "medium",
                })

            elif category == "availability":
                strategies.append({
                    "risk_category": category,
                    "strategy": "supply_chain_resilience",
                    "actions": [
                        "Develop alternate suppliers immediately",
                        "Increase safety stock levels",
                        "Establish backup supply agreements",
                    ],
                    "priority": "high",
                })

            elif category == "compliance":
                strategies.append({
                    "risk_category": category,
                    "strategy": "compliance_improvement",
                    "actions": [
                        "Request certification roadmap from supplier",
                        "Conduct compliance audit",
                        "Add certification requirements to contracts",
                    ],
                    "priority": "medium",
                })

            elif category == "operational":
                strategies.append({
                    "risk_category": category,
                    "strategy": "lead_time_reduction",
                    "actions": [
                        "Negotiate shorter lead times",
                        "Implement vendor-managed inventory",
                        "Consider local/regional alternatives",
                    ],
                    "priority": "low",
                })

        return strategies

    def _generate_recommendations(self, data: Dict[str, Any]) -> List[str]:
        """Generate actionable recommendations"""
        recommendations = []

        risk_assessment = data.get("risk_assessment", {})
        risk_level = risk_assessment.get("overall_risk_level")

        if risk_level == "high":
            recommendations.append(
                "HIGH RISK: Immediate action required to mitigate supplier risks"
            )
            recommendations.append(
                "Prioritize development of alternative suppliers"
            )

        elif risk_level == "medium":
            recommendations.append(
                "MEDIUM RISK: Monitor supplier closely and implement mitigation strategies"
            )

        else:
            recommendations.append(
                "LOW RISK: Continue standard monitoring procedures"
            )

        # Add specific recommendations from mitigation strategies
        strategies = data.get("mitigation_strategies", [])
        for strategy in strategies[:3]:  # Top 3 strategies
            if strategy.get("priority") == "high":
                recommendations.append(
                    f"Priority action: {strategy['actions'][0]}"
                )

        return recommendations
