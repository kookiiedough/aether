"""FastAPI main application - AETHER System Orchestrator."""
import asyncio
import uuid
from pathlib import Path
from datetime import datetime
from typing import Dict
from fastapi import FastAPI, HTTPException, BackgroundTasks
from fastapi.responses import FileResponse
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from backend.models import (
    GenerateReportRequest, 
    GenerateReportResponse, 
    JobStatusResponse,
    GenerationStatus
)
from backend.config import settings
from backend.llm_gateway import LLMGateway
from backend.parser import ReportParser
from backend.visual_engine import VisualEngine
from backend.pdf_renderer import PDFRenderer

# Initialize FastAPI app
app = FastAPI(
    title="AETHER API",
    description="Automated Expertise & Transcendent Heuristic Engagement Renderer",
    version="1.0.0"
)

# CORS middleware for frontend access
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, specify exact origins
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Serve static files
app.mount("/static", StaticFiles(directory="frontend"), name="static")
app.mount("/outputs", StaticFiles(directory=settings.output_dir), name="outputs")

# Job storage (in production, use Redis or similar)
jobs: Dict[str, Dict] = {}


class ReportGenerator:
    """Orchestrates the complete report generation pipeline."""
    
    def __init__(self):
        self.llm_gateway = LLMGateway()
        self.parser = ReportParser()
        self.visual_engine = VisualEngine()
        self.pdf_renderer = PDFRenderer()
    
    async def generate(self, job_id: str, topic: str):
        """Execute the complete AETHER pipeline."""
        try:
            # Update status
            jobs[job_id]["status"] = GenerationStatus.GENERATING_TEXT
            jobs[job_id]["message"] = "Invoking expert persona..."
            jobs[job_id]["progress"] = 10
            
            # Step 1: Generate expert report via LLM
            async def progress_callback(message: str, progress: int):
                jobs[job_id]["message"] = message
                jobs[job_id]["progress"] = progress
            
            markdown_text = await self.llm_gateway.generate_report(topic, progress_callback)
            
            # Step 2: Parse and structure
            jobs[job_id]["status"] = GenerationStatus.PARSING
            jobs[job_id]["message"] = "Analyzing report structure..."
            jobs[job_id]["progress"] = 85
            
            report = self.parser.parse(markdown_text, topic)
            tone = self.parser.classify_tone(markdown_text)
            
            # Step 3: Generate visual design
            jobs[job_id]["message"] = "Designing visual presentation..."
            jobs[job_id]["progress"] = 90
            
            visual_config = self.visual_engine.generate_config(report, tone)
            layout_grammar = self.visual_engine.generate_layout_grammar(report, visual_config)
            
            # Step 4: Render PDF
            jobs[job_id]["status"] = GenerationStatus.RENDERING
            jobs[job_id]["message"] = "Rendering beautiful PDF..."
            jobs[job_id]["progress"] = 95
            
            # Generate unique filename
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            safe_topic = "".join(c for c in topic if c.isalnum() or c in (' ', '-', '_'))[:50]
            filename = f"{safe_topic}_{timestamp}.pdf"
            
            output_path = settings.output_dir / filename
            
            pdf_path = self.pdf_renderer.render(
                report, 
                visual_config, 
                layout_grammar, 
                output_path
            )
            
            # Generate preview
            preview_path = self.pdf_renderer.generate_preview(pdf_path)
            
            # Complete
            jobs[job_id]["status"] = GenerationStatus.COMPLETED
            jobs[job_id]["message"] = "Report generated successfully!"
            jobs[job_id]["progress"] = 100
            jobs[job_id]["pdf_url"] = f"/outputs/{filename}"
            jobs[job_id]["preview_url"] = f"/outputs/{preview_path.name}" if preview_path.exists() else None
            jobs[job_id]["completed_at"] = datetime.now().isoformat()
            
        except Exception as e:
            jobs[job_id]["status"] = GenerationStatus.FAILED
            jobs[job_id]["message"] = "Generation failed"
            jobs[job_id]["error"] = str(e)
            jobs[job_id]["progress"] = 0


# Global generator instance
generator = ReportGenerator()


@app.get("/")
async def root():
    """Serve the frontend."""
    return FileResponse("frontend/index.html")


@app.get("/health")
async def health_check():
    """Health check endpoint."""
    return {
        "status": "healthy",
        "version": "1.0.0",
        "system": "AETHER v1.0 'Stylus'"
    }


@app.post("/api/generate", response_model=GenerateReportResponse)
async def generate_report(request: GenerateReportRequest, background_tasks: BackgroundTasks):
    """
    Initiate report generation for a topic.
    
    This endpoint starts the generation process in the background and returns a job ID
    that can be used to check the status.
    """
    # Create job
    job_id = str(uuid.uuid4())
    
    jobs[job_id] = {
        "job_id": job_id,
        "topic": request.topic,
        "status": GenerationStatus.PENDING,
        "progress": 0,
        "message": "Job queued",
        "created_at": datetime.now().isoformat(),
        "pdf_url": None,
        "preview_url": None,
        "error": None
    }
    
    # Start generation in background
    background_tasks.add_task(generator.generate, job_id, request.topic)
    
    return GenerateReportResponse(
        job_id=job_id,
        status=GenerationStatus.PENDING,
        message="Report generation started"
    )


@app.get("/api/status/{job_id}", response_model=JobStatusResponse)
async def get_job_status(job_id: str):
    """
    Check the status of a report generation job.
    
    Returns current progress, status, and download URLs when complete.
    """
    if job_id not in jobs:
        raise HTTPException(status_code=404, detail="Job not found")
    
    job = jobs[job_id]
    
    return JobStatusResponse(
        job_id=job_id,
        status=job["status"],
        progress=job["progress"],
        message=job["message"],
        pdf_url=job.get("pdf_url"),
        preview_url=job.get("preview_url"),
        error=job.get("error")
    )


@app.get("/api/download/{job_id}")
async def download_report(job_id: str):
    """Download the generated PDF report."""
    if job_id not in jobs:
        raise HTTPException(status_code=404, detail="Job not found")
    
    job = jobs[job_id]
    
    if job["status"] != GenerationStatus.COMPLETED:
        raise HTTPException(status_code=400, detail="Report not ready yet")
    
    if not job.get("pdf_url"):
        raise HTTPException(status_code=404, detail="PDF not found")
    
    # Extract filename from URL
    filename = job["pdf_url"].replace("/outputs/", "")
    file_path = settings.output_dir / filename
    
    if not file_path.exists():
        raise HTTPException(status_code=404, detail="File not found")
    
    return FileResponse(
        file_path,
        media_type="application/pdf",
        filename=filename
    )


@app.on_event("shutdown")
async def shutdown_event():
    """Cleanup on shutdown."""
    await generator.llm_gateway.close()


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "main:app",
        host=settings.host,
        port=settings.port,
        reload=settings.debug
    )
