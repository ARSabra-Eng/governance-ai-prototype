"""
Data models for the Governance AI Agent Platform.
"""
from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any
from datetime import datetime
from enum import Enum


class StageGate(str, Enum):
    """Project stage gates."""
    INITIATION = "Initiation"
    PLANNING = "Planning"
    EXECUTION = "Execution"
    MONITORING = "Monitoring"
    CLOSURE = "Closure"


class RiskLevel(str, Enum):
    """Risk severity levels."""
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"


class DocumentType(str, Enum):
    """Types of project documents."""
    CHARTER = "charter"
    PLAN = "plan"
    REPORT = "report"
    RISK_REGISTER = "risk_register"
    SCHEDULE = "schedule"
    BUDGET = "budget"
    STAKEHOLDER_ANALYSIS = "stakeholder_analysis"
    KPI_REPORT = "kpi_report"
    OTHER = "other"


class Document(BaseModel):
    """Represents a project document."""
    id: str
    name: str
    type: DocumentType
    file_path: str
    uploaded_at: datetime
    processed: bool = False
    metadata: Dict[str, Any] = Field(default_factory=dict)


class Risk(BaseModel):
    """Represents a project risk."""
    id: str
    description: str
    category: str
    probability: float = Field(ge=0.0, le=1.0)
    impact: float = Field(ge=0.0, le=1.0)
    severity: RiskLevel
    mitigation_strategy: Optional[str] = None
    owner: Optional[str] = None
    status: str = "open"
    identified_at: datetime = Field(default_factory=datetime.utcnow)


class Stakeholder(BaseModel):
    """Represents a project stakeholder."""
    id: str
    name: str
    role: str
    influence: float = Field(ge=0.0, le=1.0)
    interest: float = Field(ge=0.0, le=1.0)
    engagement_level: str = "unaware"
    contact_info: Optional[str] = None


class KPI(BaseModel):
    """Represents a Key Performance Indicator."""
    id: str
    name: str
    description: str
    target_value: float
    current_value: Optional[float] = None
    unit: str
    trend: Optional[str] = None
    last_updated: datetime = Field(default_factory=datetime.utcnow)


class Project(BaseModel):
    """Represents a project."""
    id: str
    name: str
    description: Optional[str] = None
    current_stage: StageGate = StageGate.INITIATION
    start_date: Optional[datetime] = None
    end_date: Optional[datetime] = None
    budget: Optional[float] = None
    spent: float = 0.0
    manager: Optional[str] = None
    status: str = "active"
    created_at: datetime = Field(default_factory=datetime.utcnow)


class StageGateCompliance(BaseModel):
    """Represents compliance status for a stage gate."""
    stage: StageGate
    compliant: bool
    completed_criteria: List[str] = Field(default_factory=list)
    missing_criteria: List[str] = Field(default_factory=list)
    recommendations: List[str] = Field(default_factory=list)
    assessed_at: datetime = Field(default_factory=datetime.utcnow)


class AgentResponse(BaseModel):
    """Standard response from an AI agent."""
    success: bool
    message: str
    data: Optional[Dict[str, Any]] = None
    errors: List[str] = Field(default_factory=list)
    warnings: List[str] = Field(default_factory=list)
