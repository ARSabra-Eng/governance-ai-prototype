"""
Base agent class and agent implementations for governance automation.
"""
from abc import ABC, abstractmethod
from typing import List, Dict, Any, Optional
import logging

from ..models.schemas import (
    Project, Document, Risk, Stakeholder, KPI, 
    StageGateCompliance, AgentResponse, StageGate
)
from ..config.settings import Settings

logger = logging.getLogger(__name__)


class BaseAgent(ABC):
    """Abstract base class for all governance AI agents."""
    
    def __init__(self, settings: Settings):
        self.settings = settings
        self.name = self.__class__.__name__
    
    @abstractmethod
    async def execute(self, **kwargs) -> AgentResponse:
        """Execute the agent's primary function."""
        pass
    
    def _create_response(
        self, 
        success: bool, 
        message: str, 
        data: Optional[Dict[str, Any]] = None,
        errors: Optional[List[str]] = None,
        warnings: Optional[List[str]] = None
    ) -> AgentResponse:
        """Helper to create standardized responses."""
        return AgentResponse(
            success=success,
            message=message,
            data=data or {},
            errors=errors or [],
            warnings=warnings or []
        )


class DocumentAnalysisAgent(BaseAgent):
    """Agent for analyzing project documents."""
    
    async def execute(self, document: Document, analysis_type: str = "summary") -> AgentResponse:
        """
        Analyze a project document.
        
        Args:
            document: The document to analyze
            analysis_type: Type of analysis (summary, compliance, risk_extraction, etc.)
        """
        try:
            logger.info(f"Analyzing document {document.name} with type {analysis_type}")
            
            # Placeholder for LLM-based document analysis
            # In production, this would call LangChain/OpenAI to process the document
            
            response_data = {
                "document_id": document.id,
                "document_name": document.name,
                "analysis_type": analysis_type,
                "status": "completed",
                "insights": []
            }
            
            return self._create_response(
                success=True,
                message=f"Document analysis completed for {document.name}",
                data=response_data
            )
        except Exception as e:
            logger.error(f"Document analysis failed: {str(e)}")
            return self._create_response(
                success=False,
                message="Document analysis failed",
                errors=[str(e)]
            )


class StageGateComplianceAgent(BaseAgent):
    """Agent for assessing stage-gate compliance."""
    
    # Define criteria for each stage gate
    STAGE_CRITERIA = {
        StageGate.INITIATION: [
            "Project charter approved",
            "Stakeholders identified",
            "Initial budget estimated",
            "Business case documented"
        ],
        StageGate.PLANNING: [
            "Project plan complete",
            "Risk register created",
            "Schedule baseline established",
            "Resource plan approved",
            "Communication plan defined"
        ],
        StageGate.EXECUTION: [
            "Deliverables in progress",
            "Status reports regular",
            "Change requests managed",
            "Quality checks performed"
        ],
        StageGate.MONITORING: [
            "KPIs tracked",
            "Budget variance analyzed",
            "Schedule variance analyzed",
            "Risk mitigation active"
        ],
        StageGate.CLOSURE: [
            "All deliverables accepted",
            "Lessons learned documented",
            "Final report submitted",
            "Resources released",
            "Contract closure complete"
        ]
    }
    
    async def execute(self, project: Project, completed_items: List[str]) -> AgentResponse:
        """
        Assess compliance for the current stage gate.
        
        Args:
            project: The project to assess
            completed_items: List of criteria already completed
        """
        try:
            current_stage = project.current_stage
            required_criteria = self.STAGE_CRITERIA.get(current_stage, [])
            
            completed = [item for item in required_criteria if item in completed_items]
            missing = [item for item in required_criteria if item not in completed_items]
            
            compliant = len(missing) == 0
            
            recommendations = []
            if missing:
                recommendations.append(f"Complete {len(missing)} remaining criteria before stage gate review")
                recommendations.extend([f"- {item}" for item in missing[:3]])
            
            response_data = {
                "project_id": project.id,
                "project_name": project.name,
                "stage": current_stage.value,
                "compliant": compliant,
                "completion_percentage": round(len(completed) / len(required_criteria) * 100, 1) if required_criteria else 0,
                "completed_criteria": completed,
                "missing_criteria": missing
            }
            
            return self._create_response(
                success=True,
                message=f"Stage gate compliance assessed for {current_stage.value}",
                data=response_data,
                warnings=recommendations if not compliant else []
            )
        except Exception as e:
            logger.error(f"Stage gate compliance assessment failed: {str(e)}")
            return self._create_response(
                success=False,
                message="Stage gate compliance assessment failed",
                errors=[str(e)]
            )


class RiskAnalysisAgent(BaseAgent):
    """Agent for analyzing and monitoring project risks."""
    
    async def execute(self, risks: List[Risk], project_context: Optional[Dict] = None) -> AgentResponse:
        """
        Analyze project risks and provide insights.
        
        Args:
            risks: List of identified risks
            project_context: Additional project context for analysis
        """
        try:
            logger.info(f"Analyzing {len(risks)} risks")
            
            # Categorize risks by severity
            critical_risks = [r for r in risks if r.severity.value == "critical"]
            high_risks = [r for r in risks if r.severity.value == "high"]
            
            # Calculate overall risk exposure
            total_exposure = sum(r.probability * r.impact for r in risks)
            avg_exposure = total_exposure / len(risks) if risks else 0
            
            # Generate recommendations
            recommendations = []
            if critical_risks:
                recommendations.append(f"Immediate attention needed: {len(critical_risks)} critical risk(s)")
            if high_risks:
                recommendations.append(f"Priority monitoring: {len(high_risks)} high-risk item(s)")
            
            response_data = {
                "total_risks": len(risks),
                "by_severity": {
                    "critical": len(critical_risks),
                    "high": len(high_risks),
                    "medium": len([r for r in risks if r.severity.value == "medium"]),
                    "low": len([r for r in risks if r.severity.value == "low"])
                },
                "risk_exposure": {
                    "total": round(total_exposure, 2),
                    "average": round(avg_exposure, 2)
                },
                "top_risks": [
                    {"id": r.id, "description": r.description, "severity": r.severity.value}
                    for r in sorted(risks, key=lambda x: x.probability * x.impact, reverse=True)[:5]
                ],
                "recommendations": recommendations
            }
            
            return self._create_response(
                success=True,
                message="Risk analysis completed",
                data=response_data
            )
        except Exception as e:
            logger.error(f"Risk analysis failed: {str(e)}")
            return self._create_response(
                success=False,
                message="Risk analysis failed",
                errors=[str(e)]
            )


class StakeholderInsightAgent(BaseAgent):
    """Agent for stakeholder analysis and engagement recommendations."""
    
    async def execute(self, stakeholders: List[Stakeholder]) -> AgentResponse:
        """
        Analyze stakeholder landscape and provide engagement recommendations.
        
        Args:
            stakeholders: List of project stakeholders
        """
        try:
            # Map stakeholders to power-interest grid
            high_power_high_interest = []
            high_power_low_interest = []
            low_power_high_interest = []
            low_power_low_interest = []
            
            for s in stakeholders:
                if s.influence >= 0.7 and s.interest >= 0.7:
                    high_power_high_interest.append(s)
                elif s.influence >= 0.7:
                    high_power_low_interest.append(s)
                elif s.interest >= 0.7:
                    low_power_high_interest.append(s)
                else:
                    low_power_low_interest.append(s)
            
            # Generate engagement recommendations
            recommendations = []
            if high_power_high_interest:
                recommendations.append(f"Manage closely: {len(high_power_high_interest)} key stakeholder(s)")
            if high_power_low_interest:
                recommendations.append(f"Keep satisfied: {len(high_power_low_interest)} stakeholder(s) with high influence")
            if low_power_high_interest:
                recommendations.append(f"Keep informed: {len(low_power_high_interest)} interested stakeholder(s)")
            
            response_data = {
                "total_stakeholders": len(stakeholders),
                "power_interest_matrix": {
                    "high_power_high_interest": len(high_power_high_interest),
                    "high_power_low_interest": len(high_power_low_interest),
                    "low_power_high_interest": len(low_power_high_interest),
                    "low_power_low_interest": len(low_power_low_interest)
                },
                "engagement_gaps": [
                    s.name for s in stakeholders if s.engagement_level == "unaware"
                ],
                "recommendations": recommendations
            }
            
            return self._create_response(
                success=True,
                message="Stakeholder analysis completed",
                data=response_data
            )
        except Exception as e:
            logger.error(f"Stakeholder analysis failed: {str(e)}")
            return self._create_response(
                success=False,
                message="Stakeholder analysis failed",
                errors=[str(e)]
            )


class KPIInsightAgent(BaseAgent):
    """Agent for analyzing KPI performance and trends."""
    
    async def execute(self, kpis: List[KPI]) -> AgentResponse:
        """
        Analyze KPI performance and identify areas of concern.
        
        Args:
            kpis: List of project KPIs
        """
        try:
            on_target = []
            at_risk = []
            off_target = []
            
            for kpi in kpis:
                if kpi.current_value is None:
                    continue
                    
                achievement = kpi.current_value / kpi.target_value if kpi.target_value != 0 else 0
                
                if achievement >= 0.9:
                    on_target.append(kpi)
                elif achievement >= 0.7:
                    at_risk.append(kpi)
                else:
                    off_target.append(kpi)
            
            concerns = []
            for kpi in off_target:
                concerns.append(f"{kpi.name}: {kpi.current_value}/{kpi.target_value} {kpi.unit}")
            
            response_data = {
                "total_kpis": len(kpis),
                "performance_summary": {
                    "on_target": len(on_target),
                    "at_risk": len(at_risk),
                    "off_target": len(off_target),
                    "not_measured": len([k for k in kpis if k.current_value is None])
                },
                "concerns": concerns,
                "kpis_detail": [
                    {
                        "name": k.name,
                        "target": k.target_value,
                        "current": k.current_value,
                        "unit": k.unit,
                        "trend": k.trend
                    }
                    for k in kpis
                ]
            }
            
            return self._create_response(
                success=True,
                message="KPI analysis completed",
                data=response_data,
                warnings=[f"{len(concerns)} KPI(s) need attention"] if concerns else []
            )
        except Exception as e:
            logger.error(f"KPI analysis failed: {str(e)}")
            return self._create_response(
                success=False,
                message="KPI analysis failed",
                errors=[str(e)]
            )
