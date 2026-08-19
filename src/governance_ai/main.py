"""
FastAPI application for the Governance AI Agent Platform.
"""
from fastapi import FastAPI, HTTPException, UploadFile, File
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
import logging
import uuid
from datetime import datetime
from typing import List

from .config.settings import get_settings
from .models.schemas import (
    Project, Document, Risk, Stakeholder, KPI, 
    StageGate, DocumentType, RiskLevel
)
from .agents.governance_agents import (
    DocumentAnalysisAgent, StageGateComplianceAgent,
    RiskAnalysisAgent, StakeholderInsightAgent, KPIInsightAgent
)
from .services.document_service import DocumentProcessor

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

settings = get_settings()

# In-memory storage (replace with database in production)
projects_db = {}
documents_db = {}
risks_db = {}
stakeholders_db = {}
kpis_db = {}


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan manager."""
    logger.info("Governance AI Agent Platform starting up...")
    yield
    logger.info("Governance AI Agent Platform shutting down...")


app = FastAPI(
    title=settings.app_name,
    version=settings.app_version,
    description="AI-powered platform for automating project governance, stage-gate compliance, and providing insights",
    lifespan=lifespan
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize services
document_processor = DocumentProcessor()


@app.get("/")
async def root():
    """Root endpoint."""
    return {
        "name": settings.app_name,
        "version": settings.app_version,
        "status": "running"
    }


@app.get("/health")
async def health_check():
    """Health check endpoint."""
    return {"status": "healthy"}


# Project endpoints
@app.post("/projects", response_model=Project)
async def create_project(project: Project):
    """Create a new project."""
    projects_db[project.id] = project
    logger.info(f"Project created: {project.name}")
    return project


@app.get("/projects/{project_id}", response_model=Project)
async def get_project(project_id: str):
    """Get a project by ID."""
    if project_id not in projects_db:
        raise HTTPException(status_code=404, detail="Project not found")
    return projects_db[project_id]


@app.get("/projects", response_model=List[Project])
async def list_projects():
    """List all projects."""
    return list(projects_db.values())


# Document endpoints
@app.post("/documents/upload")
async def upload_document(file: UploadFile = File(...), project_id: str = None):
    """Upload a document for analysis."""
    try:
        content = await file.read()
        filename = f"{uuid.uuid4()}_{file.filename}"
        file_path = document_processor.save_document(content, filename)
        
        doc = Document(
            id=str(uuid.uuid4()),
            name=file.filename,
            type=DocumentType.OTHER,
            file_path=file_path,
            uploaded_at=datetime.utcnow(),
            metadata={"project_id": project_id}
        )
        documents_db[doc.id] = doc
        
        return {"document_id": doc.id, "filename": doc.name, "path": doc.file_path}
    except Exception as e:
        logger.error(f"Document upload failed: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/documents/analyze")
async def analyze_document(document_id: str, analysis_type: str = "summary"):
    """Analyze a document using AI agents."""
    if document_id not in documents_db:
        raise HTTPException(status_code=404, detail="Document not found")
    
    agent = DocumentAnalysisAgent(settings)
    result = await agent.execute(
        document=documents_db[document_id],
        analysis_type=analysis_type
    )
    
    if not result.success:
        raise HTTPException(status_code=500, detail=result.errors[0])
    
    return result


# Stage Gate Compliance endpoint
@app.post("/compliance/assess")
async def assess_stage_gate_compliance(project_id: str, completed_items: List[str]):
    """Assess stage-gate compliance for a project."""
    if project_id not in projects_db:
        raise HTTPException(status_code=404, detail="Project not found")
    
    agent = StageGateComplianceAgent(settings)
    result = await agent.execute(
        project=projects_db[project_id],
        completed_items=completed_items
    )
    
    return result


# Risk Analysis endpoint
@app.post("/risks/analyze")
async def analyze_risks(project_id: str = None):
    """Analyze project risks."""
    risks = list(risks_db.values())
    if project_id:
        risks = [r for r in risks if r.metadata.get('project_id') == project_id]
    
    agent = RiskAnalysisAgent(settings)
    result = await agent.execute(risks=risks)
    
    return result


@app.post("/risks", response_model=Risk)
async def create_risk(risk: Risk):
    """Create or update a risk."""
    risks_db[risk.id] = risk
    return risk


# Stakeholder Analysis endpoint
@app.post("/stakeholders/analyze")
async def analyze_stakeholders(project_id: str = None):
    """Analyze project stakeholders."""
    stakeholders = list(stakeholders_db.values())
    if project_id:
        stakeholders = [s for s in stakeholders if s.metadata.get('project_id') == project_id]
    
    agent = StakeholderInsightAgent(settings)
    result = await agent.execute(stakeholders=stakeholders)
    
    return result


@app.post("/stakeholders", response_model=Stakeholder)
async def create_stakeholder(stakeholder: Stakeholder):
    """Create or update a stakeholder."""
    stakeholders_db[stakeholder.id] = stakeholder
    return stakeholder


# KPI Analysis endpoint
@app.post("/kpis/analyze")
async def analyze_kpis(project_id: str = None):
    """Analyze project KPIs."""
    kpis = list(kpis_db.values())
    if project_id:
        kpis = [k for k in kpis if k.metadata.get('project_id') == project_id]
    
    agent = KPIInsightAgent(settings)
    result = await agent.execute(kpis=kpis)
    
    return result


@app.post("/kpis", response_model=KPI)
async def create_kpi(kpi: KPI):
    """Create or update a KPI."""
    kpis_db[kpi.id] = kpi
    return kpi


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host=settings.api_host, port=settings.api_port)
