"""
Unit tests for the Governance AI Agent Platform.
"""
import pytest
from datetime import datetime
from src.governance_ai.models.schemas import (
    Project, Risk, Stakeholder, KPI, StageGate, 
    RiskLevel, DocumentType, Document
)
from src.governance_ai.config.settings import Settings


class TestModels:
    """Test data model creation and validation."""
    
    def test_project_creation(self):
        """Test creating a project with valid data."""
        project = Project(
            id="proj-001",
            name="Test Project",
            description="A test project",
            current_stage=StageGate.PLANNING,
            budget=100000.0
        )
        assert project.id == "proj-001"
        assert project.name == "Test Project"
        assert project.current_stage == StageGate.PLANNING
        assert project.status == "active"
    
    def test_risk_creation(self):
        """Test creating a risk with valid data."""
        risk = Risk(
            id="risk-001",
            description="Budget overrun",
            category="Financial",
            probability=0.7,
            impact=0.8,
            severity=RiskLevel.HIGH
        )
        assert risk.probability == 0.7
        assert risk.impact == 0.8
        assert risk.severity == RiskLevel.HIGH
    
    def test_stakeholder_creation(self):
        """Test creating a stakeholder with valid data."""
        stakeholder = Stakeholder(
            id="stake-001",
            name="John Doe",
            role="Sponsor",
            influence=0.9,
            interest=0.8
        )
        assert stakeholder.influence == 0.9
        assert stakeholder.interest == 0.8
    
    def test_kpi_creation(self):
        """Test creating a KPI with valid data."""
        kpi = KPI(
            id="kpi-001",
            name="Schedule Performance Index",
            description="Measure of schedule efficiency",
            target_value=1.0,
            current_value=0.95,
            unit="ratio"
        )
        assert kpi.target_value == 1.0
        assert kpi.current_value == 0.95


class TestSettings:
    """Test configuration settings."""
    
    def test_default_settings(self):
        """Test default settings are loaded correctly."""
        settings = Settings()
        assert settings.app_name == "Governance AI Agent Platform"
        assert settings.api_port == 8000
        assert len(settings.stage_gates) == 5
        assert "Initiation" in settings.stage_gates
    
    def test_stage_gates_configuration(self):
        """Test stage gates are properly configured."""
        settings = Settings()
        expected_gates = ["Initiation", "Planning", "Execution", "Monitoring", "Closure"]
        assert settings.stage_gates == expected_gates


@pytest.mark.asyncio
class TestAgents:
    """Test AI agent functionality."""
    
    @pytest.fixture
    def settings(self):
        return Settings()
    
    @pytest.fixture
    def sample_project(self):
        return Project(
            id="proj-001",
            name="Test Project",
            current_stage=StageGate.PLANNING
        )
    
    @pytest.fixture
    def sample_risks(self):
        return [
            Risk(
                id="risk-001",
                description="Critical risk",
                category="Technical",
                probability=0.9,
                impact=0.9,
                severity=RiskLevel.CRITICAL
            ),
            Risk(
                id="risk-002",
                description="Low risk",
                category="Operational",
                probability=0.3,
                impact=0.2,
                severity=RiskLevel.LOW
            )
        ]
    
    async def test_stage_gate_compliance_agent(self, settings, sample_project):
        """Test stage gate compliance assessment."""
        from src.governance_ai.agents.governance_agents import StageGateComplianceAgent
        
        agent = StageGateComplianceAgent(settings)
        completed_items = ["Project plan complete", "Risk register created"]
        
        result = await agent.execute(
            project=sample_project,
            completed_items=completed_items
        )
        
        assert result.success is True
        assert "data" in result.data
        assert result.data["stage"] == "Planning"
    
    async def test_risk_analysis_agent(self, settings, sample_risks):
        """Test risk analysis functionality."""
        from src.governance_ai.agents.governance_agents import RiskAnalysisAgent
        
        agent = RiskAnalysisAgent(settings)
        result = await agent.execute(risks=sample_risks)
        
        assert result.success is True
        assert result.data["total_risks"] == 2
        assert result.data["by_severity"]["critical"] == 1
        assert result.data["by_severity"]["low"] == 1
