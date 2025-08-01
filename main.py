"""
MedSafe AI - Medication & Insurance Safety System
FastAPI backend with CrewAI multi-agent orchestration
"""

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse, FileResponse
from fastapi.staticfiles import StaticFiles
import logging
import uvicorn
from typing import Dict, Any
import os

from models.input import MedicationRequest, MedicationResponse
from agents.orchestrator import MedSafeOrchestratorAgent
from utils.memory import MemoryManager

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Initialize FastAPI app
app = FastAPI(
    title="MedSafe AI Backend",
    description="Medication & Insurance Safety System with CrewAI Multi-Agent Orchestration",
    version="1.0.0"
)

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, specify exact origins
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize global components
memory_manager = MemoryManager()
orchestrator_agent = MedSafeOrchestratorAgent()

@app.get("/")
async def root():
    """Health check endpoint"""
    return {"message": "MedSafe AI Backend is running", "status": "healthy"}

@app.get("/health")
async def health_check():
    """Detailed health check"""
    return {
        "status": "healthy",
        "service": "MedSafe AI Backend",
        "agents_status": "operational",
        "memory_status": "operational"
    }

@app.post("/run", response_model=MedicationResponse)
async def analyze_medications(request: MedicationRequest) -> MedicationResponse:
    """
    Main endpoint for medication safety analysis
    
    Args:
        request: MedicationRequest containing medications and allergies
        
    Returns:
        MedicationResponse with analysis results and reports
    """
    try:
        logger.info(f"Received medication analysis request: {len(request.medications)} medications, {len(request.allergies)} allergies")
        
        # Create session ID for this analysis
        session_id = memory_manager.create_session(
            medications=request.medications,
            allergies=request.allergies
        )
        
        # Run the multi-agent orchestration
        result = await orchestrator_agent.orchestrate_analysis(
            medications=request.medications,
            allergies=request.allergies,
            session_id=session_id
        )
        
        # Extract reports from the orchestration result
        patient_report = result.get("patient_report", "Analysis completed but report generation failed.")
        technical_report = result.get("technical_report", "Technical analysis completed but detailed report unavailable.")
        
        logger.info(f"Analysis completed successfully for session {session_id}")
        
        return MedicationResponse(
            status="complete",
            report=patient_report,
            techReport=technical_report,
            session_id=session_id,
            medications_analyzed=request.medications,
            interactions_found=len([line for line in patient_report.split('\n') if 'interaction' in line.lower()]),
            high_risk_interactions=len([line for line in patient_report.split('\n') if 'high' in line.lower() and 'risk' in line.lower()]),
            alternatives_suggested=len([line for line in patient_report.split('\n') if 'alternative' in line.lower() or 'safer' in line.lower()]),
            overall_risk_level="MODERATE" if "high" in patient_report.lower() else "LOW"
        )
        
    except Exception as e:
        logger.error(f"Error during medication analysis: {str(e)}")
        
        # Return error response with details
        error_response = MedicationResponse(
            status="error",
            report=f"Analysis failed: {str(e)}",
            techReport=f"Technical Error: {str(e)}",
            session_id="error"
        )
        
        return error_response

@app.get("/session/{session_id}")
async def get_session_details(session_id: str) -> Dict[str, Any]:
    """
    Retrieve details for a specific analysis session
    
    Args:
        session_id: Session identifier
        
    Returns:
        Session details and analysis history
    """
    try:
        session_data = memory_manager.get_session_data(session_id)
        if not session_data:
            raise HTTPException(status_code=404, detail="Session not found")
        
        return {
            "session_id": session_id,
            "status": "found",
            "data": session_data
        }
        
    except Exception as e:
        logger.error(f"Error retrieving session {session_id}: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Error retrieving session: {str(e)}")

@app.delete("/session/{session_id}")
async def clear_session(session_id: str) -> Dict[str, str]:
    """
    Clear a specific analysis session from memory
    
    Args:
        session_id: Session identifier to clear
        
    Returns:
        Confirmation of session clearing
    """
    try:
        success = memory_manager.clear_session(session_id)
        if success:
            return {"status": "cleared", "session_id": session_id}
        else:
            raise HTTPException(status_code=404, detail="Session not found")
            
    except Exception as e:
        logger.error(f"Error clearing session {session_id}: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Error clearing session: {str(e)}")

@app.get("/sessions")
async def list_sessions() -> Dict[str, Any]:
    """
    List all active analysis sessions
    
    Returns:
        List of active sessions with basic info
    """
    try:
        sessions = memory_manager.list_sessions()
        return {
            "status": "success",
            "session_count": len(sessions),
            "sessions": sessions
        }
        
    except Exception as e:
        logger.error(f"Error listing sessions: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Error listing sessions: {str(e)}")

# Add API proxy endpoint to handle frontend requests
@app.post("/api/run")
async def api_proxy(request: MedicationRequest) -> MedicationResponse:
    """Proxy endpoint for frontend API calls"""
    return await analyze_medications(request)

# Mount static files - serve frontend from public directory
if os.path.exists("public"):
    app.mount("/static", StaticFiles(directory="public"), name="static")
    
    @app.get("/app")
    async def serve_frontend():
        """Serve the frontend application"""
        return FileResponse("public/index.html")

if __name__ == "__main__":
    # Run the FastAPI server
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=5000,
        reload=True,
        log_level="info"
    )
