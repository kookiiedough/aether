"""Pydantic models for request/response schemas and internal data structures."""
from typing import Optional, List, Dict, Any
from pydantic import BaseModel, Field
from enum import Enum


class GenerationStatus(str, Enum):
    """Status of report generation job."""
    PENDING = "pending"
    GENERATING_TEXT = "generating_text"
    PARSING = "parsing"
    RENDERING = "rendering"
    COMPLETED = "completed"
    FAILED = "failed"


class GenerateReportRequest(BaseModel):
    """Request model for report generation."""
    topic: str = Field(..., min_length=3, max_length=500, description="Topic for the expert report")
    
    class Config:
        json_schema_extra = {
            "example": {
                "topic": "The Future of Quantum Battery Technology"
            }
        }


class GenerateReportResponse(BaseModel):
    """Response model for report generation initiation."""
    job_id: str
    status: GenerationStatus
    message: str


class JobStatusResponse(BaseModel):
    """Response model for job status check."""
    job_id: str
    status: GenerationStatus
    progress: int = Field(ge=0, le=100, description="Progress percentage")
    message: str
    pdf_url: Optional[str] = None
    preview_url: Optional[str] = None
    error: Optional[str] = None


class ExpertProfile(BaseModel):
    """Extracted expert profile from generated report."""
    name: str
    credentials: str


class ReportSection(BaseModel):
    """Structured representation of a report section."""
    level: int = Field(ge=1, le=6, description="Heading level (1-6)")
    title: str
    content: str
    word_count: int
    subsections: List['ReportSection'] = []
    key_sentences: List[str] = []


class ReportStructure(BaseModel):
    """Complete structured representation of parsed report."""
    title: str
    topic: str
    expert: Optional[ExpertProfile] = None
    sections: List[ReportSection]
    key_insights: List[str] = []
    stats: Dict[str, Any] = Field(default_factory=dict)
    raw_markdown: str


class VisualConfig(BaseModel):
    """Configuration for visual rendering."""
    color_palette: Dict[str, str]
    font_heading: str
    font_body: str
    layout_style: str = "modern"
    topic_category: str = "default"


class DiagramRequest(BaseModel):
    """Request for diagram generation."""
    diagram_type: str = Field(..., description="Type: mermaid, chart")
    content: str
    title: Optional[str] = None


# Update forward references
ReportSection.model_rebuild()
