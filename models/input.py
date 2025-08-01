"""
Pydantic models for MedSafe AI API input and output validation
"""

from pydantic import BaseModel, Field, validator
from typing import List, Optional, Dict, Any
from datetime import datetime

class MedicationRequest(BaseModel):
    """
    Request model for medication safety analysis
    """
    medications: List[str] = Field(
        ..., 
        description="List of medication names to analyze",
        min_items=1,
        max_items=20,
        example=["Lipitor", "Metformin", "Warfarin"]
    )
    
    allergies: List[str] = Field(
        default=[],
        description="List of known patient allergies",
        max_items=10,
        example=["penicillin", "sulfa"]
    )
    
    patient_age: Optional[int] = Field(
        default=None,
        description="Patient age for age-specific considerations",
        ge=0,
        le=120
    )
    
    patient_weight: Optional[float] = Field(
        default=None,
        description="Patient weight in kg for dosing considerations",
        ge=1.0,
        le=300.0
    )
    
    insurance_plan: Optional[str] = Field(
        default=None,
        description="Insurance plan identifier for formulary lookup",
        max_length=100
    )
    
    additional_conditions: Optional[List[str]] = Field(
        default=[],
        description="Additional medical conditions to consider",
        max_items=10
    )
    
    analysis_options: Optional[Dict[str, bool]] = Field(
        default={
            "include_cost_analysis": True,
            "include_alternatives": True,
            "include_formulary_check": True,
            "detailed_interactions": True
        },
        description="Options to customize the analysis scope"
    )
    
    @validator('medications')
    def validate_medications(cls, v):
        """Validate medication list"""
        if not v:
            raise ValueError("At least one medication must be provided")
        
        # Remove empty strings and duplicates
        cleaned_meds = list(set([med.strip() for med in v if med.strip()]))
        
        if not cleaned_meds:
            raise ValueError("At least one valid medication name must be provided")
        
        # Check for very short medication names (likely invalid)
        for med in cleaned_meds:
            if len(med) < 2:
                raise ValueError(f"Medication name '{med}' is too short to be valid")
        
        return cleaned_meds
    
    @validator('allergies')
    def validate_allergies(cls, v):
        """Validate allergies list"""
        if v is None:
            return []
        
        # Remove empty strings and duplicates
        cleaned_allergies = list(set([allergy.strip().lower() for allergy in v if allergy.strip()]))
        return cleaned_allergies
    
    @validator('additional_conditions')
    def validate_conditions(cls, v):
        """Validate additional conditions list"""
        if v is None:
            return []
        
        cleaned_conditions = [condition.strip() for condition in v if condition.strip()]
        return cleaned_conditions
    
    class Config:
        schema_extra = {
            "example": {
                "medications": ["Atorvastatin", "Metformin", "Lisinopril"],
                "allergies": ["penicillin"],
                "patient_age": 65,
                "patient_weight": 75.0,
                "insurance_plan": "medicare_advantage",
                "additional_conditions": ["Type 2 Diabetes", "Hypertension"],
                "analysis_options": {
                    "include_cost_analysis": True,
                    "include_alternatives": True,
                    "include_formulary_check": True,
                    "detailed_interactions": True
                }
            }
        }

class MedicationResponse(BaseModel):
    """
    Response model for medication safety analysis results
    """
    status: str = Field(
        ...,
        description="Analysis status",
        pattern="^(complete|error|partial)$"
    )
    
    report: str = Field(
        ...,
        description="Patient-friendly report text"
    )
    
    techReport: str = Field(
        ...,
        description="Technical report for healthcare providers"
    )
    
    session_id: str = Field(
        ...,
        description="Unique session identifier for this analysis"
    )
    
    analysis_timestamp: Optional[datetime] = Field(
        default_factory=datetime.now,
        description="Timestamp when analysis was completed"
    )
    
    medications_analyzed: Optional[List[str]] = Field(
        default=[],
        description="List of medications that were analyzed"
    )
    
    interactions_found: Optional[int] = Field(
        default=0,
        description="Total number of drug interactions found",
        ge=0
    )
    
    high_risk_interactions: Optional[int] = Field(
        default=0,
        description="Number of high-risk interactions found",
        ge=0
    )
    
    alternatives_suggested: Optional[int] = Field(
        default=0,
        description="Number of alternative medications suggested",
        ge=0
    )
    
    estimated_monthly_cost: Optional[float] = Field(
        default=None,
        description="Estimated monthly medication cost",
        ge=0
    )
    
    potential_monthly_savings: Optional[float] = Field(
        default=None,
        description="Potential monthly savings identified",
        ge=0
    )
    
    overall_risk_level: Optional[str] = Field(
        default=None,
        description="Overall risk assessment",
        pattern="^(MINIMAL|LOW|MODERATE|HIGH|VERY_HIGH)$"
    )
    
    coverage_score: Optional[float] = Field(
        default=None,
        description="Insurance coverage score (0-100)",
        ge=0,
        le=100
    )
    
    safety_score: Optional[float] = Field(
        default=None,
        description="Overall safety score (0-100)",
        ge=0,
        le=100
    )
    
    structured_data: Optional[Dict[str, Any]] = Field(
        default=None,
        description="Structured data for frontend table generation"
    )
    
    warnings: Optional[List[str]] = Field(
        default=[],
        description="Analysis warnings or limitations"
    )
    
    recommendations_summary: Optional[List[str]] = Field(
        default=[],
        description="Key recommendations summary"
    )
    
    next_steps: Optional[List[str]] = Field(
        default=[],
        description="Recommended next steps for patient"
    )
    
    error_details: Optional[str] = Field(
        default=None,
        description="Error details if status is 'error'"
    )
    
    analysis_completeness: Optional[float] = Field(
        default=1.0,
        description="Completeness of analysis (0.0-1.0)",
        ge=0.0,
        le=1.0
    )
    
    @validator('status')
    def validate_status(cls, v):
        """Validate response status"""
        valid_statuses = ["complete", "error", "partial"]
        if v not in valid_statuses:
            raise ValueError(f"Status must be one of: {valid_statuses}")
        return v
    
    @validator('error_details')
    def validate_error_details(cls, v, values):
        """Validate error details are provided when status is error"""
        if values.get('status') == 'error' and not v:
            raise ValueError("Error details must be provided when status is 'error'")
        return v
    
    class Config:
        schema_extra = {
            "example": {
                "status": "complete",
                "report": "Your medication analysis has been completed. We found 2 potential interactions that require attention...",
                "techReport": "TECHNICAL ANALYSIS REPORT\n\nMedications: Atorvastatin, Metformin, Lisinopril\nInteractions: 2 moderate-risk interactions identified...",
                "session_id": "session_20240125_123456",
                "analysis_timestamp": "2024-01-25T12:34:56.789Z",
                "medications_analyzed": ["Atorvastatin", "Metformin", "Lisinopril"],
                "interactions_found": 2,
                "high_risk_interactions": 0,
                "alternatives_suggested": 1,
                "estimated_monthly_cost": 85.50,
                "potential_monthly_savings": 25.00,
                "overall_risk_level": "MODERATE",
                "coverage_score": 78.5,
                "safety_score": 85.2,
                "warnings": [],
                "recommendations_summary": [
                    "Consider generic alternative for cost savings",
                    "Monitor blood glucose levels closely"
                ],
                "next_steps": [
                    "Schedule appointment with healthcare provider",
                    "Discuss cost-saving opportunities"
                ]
            }
        }

class SessionRequest(BaseModel):
    """
    Request model for session operations
    """
    session_id: str = Field(
        ...,
        description="Session identifier",
        min_length=1,
        max_length=100
    )
    
    operation: Optional[str] = Field(
        default="retrieve",
        description="Operation to perform",
        pattern="^(retrieve|delete|update)$"
    )
    
    class Config:
        schema_extra = {
            "example": {
                "session_id": "session_20240125_123456",
                "operation": "retrieve"
            }
        }

class SessionResponse(BaseModel):
    """
    Response model for session operations
    """
    session_id: str = Field(
        ...,
        description="Session identifier"
    )
    
    status: str = Field(
        ...,
        description="Operation status",
        pattern="^(found|not_found|deleted|error)$"
    )
    
    data: Optional[Dict[str, Any]] = Field(
        default=None,
        description="Session data if found"
    )
    
    created_at: Optional[datetime] = Field(
        default=None,
        description="Session creation timestamp"
    )
    
    last_updated: Optional[datetime] = Field(
        default=None,
        description="Last update timestamp"
    )
    
    analysis_count: Optional[int] = Field(
        default=0,
        description="Number of analyses in this session",
        ge=0
    )
    
    class Config:
        schema_extra = {
            "example": {
                "session_id": "session_20240125_123456",
                "status": "found",
                "data": {
                    "medications": ["Atorvastatin", "Metformin"],
                    "allergies": ["penicillin"],
                    "analysis_results": {}
                },
                "created_at": "2024-01-25T12:34:56.789Z",
                "last_updated": "2024-01-25T12:45:12.345Z",
                "analysis_count": 1
            }
        }

class HealthCheckResponse(BaseModel):
    """
    Response model for health check endpoints
    """
    status: str = Field(
        ...,
        description="Service health status",
        pattern="^(healthy|unhealthy|degraded)$"
    )
    
    message: str = Field(
        ...,
        description="Health status message"
    )
    
    timestamp: datetime = Field(
        default_factory=datetime.now,
        description="Health check timestamp"
    )
    
    service: str = Field(
        default="MedSafe AI Backend",
        description="Service name"
    )
    
    version: str = Field(
        default="1.0.0",
        description="Service version"
    )
    
    agents_status: Optional[str] = Field(
        default="operational",
        description="Status of AI agents system"
    )
    
    memory_status: Optional[str] = Field(
        default="operational",
        description="Status of memory management system"
    )
    
    database_status: Optional[str] = Field(
        default="operational",
        description="Status of database connections"
    )
    
    uptime_seconds: Optional[int] = Field(
        default=None,
        description="Service uptime in seconds",
        ge=0
    )
    
    class Config:
        schema_extra = {
            "example": {
                "status": "healthy",
                "message": "MedSafe AI Backend is running normally",
                "timestamp": "2024-01-25T12:34:56.789Z",
                "service": "MedSafe AI Backend",
                "version": "1.0.0",
                "agents_status": "operational",
                "memory_status": "operational",
                "database_status": "operational",
                "uptime_seconds": 3600
            }
        }

class ErrorResponse(BaseModel):
    """
    Standardized error response model
    """
    error: str = Field(
        ...,
        description="Error type or code"
    )
    
    message: str = Field(
        ...,
        description="Human-readable error message"
    )
    
    details: Optional[str] = Field(
        default=None,
        description="Additional error details"
    )
    
    timestamp: datetime = Field(
        default_factory=datetime.now,
        description="Error occurrence timestamp"
    )
    
    session_id: Optional[str] = Field(
        default=None,
        description="Session ID if applicable"
    )
    
    request_id: Optional[str] = Field(
        default=None,
        description="Request ID for tracking"
    )
    
    suggestions: Optional[List[str]] = Field(
        default=[],
        description="Suggested actions to resolve the error"
    )
    
    class Config:
        schema_extra = {
            "example": {
                "error": "VALIDATION_ERROR",
                "message": "Invalid medication list provided",
                "details": "At least one medication name must be provided",
                "timestamp": "2024-01-25T12:34:56.789Z",
                "session_id": "session_20240125_123456",
                "request_id": "req_abc123",
                "suggestions": [
                    "Provide at least one valid medication name",
                    "Check medication spelling and format"
                ]
            }
        }

# Additional validation models for specific use cases

class InteractionSummary(BaseModel):
    """
    Model for drug interaction summary
    """
    drug1: str = Field(..., description="First medication in interaction")
    drug2: str = Field(..., description="Second medication in interaction")
    risk_level: str = Field(..., pattern="^(HIGH|MODERATE|LOW)$")
    description: str = Field(..., description="Interaction description")
    clinical_significance: str = Field(..., description="Clinical significance")
    mechanism: Optional[str] = Field(default=None, description="Interaction mechanism")

class AlternativeMedication(BaseModel):
    """
    Model for alternative medication recommendations
    """
    name: str = Field(..., description="Alternative medication name")
    therapeutic_class: str = Field(..., description="Therapeutic class")
    safety_score: float = Field(..., ge=0, le=1, description="Safety score (0-1)")
    cost_advantage: Optional[float] = Field(default=None, description="Cost advantage")
    formulary_status: Optional[str] = Field(default=None, description="Insurance formulary status")
    allergy_safe: bool = Field(default=True, description="Safe considering patient allergies")

class CostBreakdown(BaseModel):
    """
    Model for medication cost breakdown
    """
    medication: str = Field(..., description="Medication name")
    retail_price: float = Field(..., ge=0, description="Retail price")
    insurance_copay: float = Field(..., ge=0, description="Insurance copay")
    monthly_cost: float = Field(..., ge=0, description="Monthly out-of-pocket cost")
    formulary_tier: Optional[str] = Field(default=None, description="Insurance formulary tier")
    generic_available: bool = Field(default=False, description="Generic version available")
    potential_savings: Optional[float] = Field(default=0, ge=0, description="Potential savings")
