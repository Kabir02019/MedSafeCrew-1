# MedSafe AI - CrewAI University Assignment

## Overview

MedSafe AI is a comprehensive medication safety system built with CrewAI multi-agent orchestration for university assignment. The system uses role-based agents to analyze medication lists for drug interactions, recommend safer alternatives, check insurance coverage, and generate detailed reports. This demonstrates advanced multi-agent collaboration with proper CrewAI implementation as required by assignment specifications.

**STATUS: FULLY OPERATIONAL** ✓ (Updated: August 2, 2025)
- CrewAI multi-agent system confirmed working with all agents executing
- Frontend displays structured, color-coded analysis results across all tabs
- Drug Interaction Specialist, Pharmaceutical Cost Analyst, and Medical Report Writer all functioning

## User Preferences

Preferred communication style: Simple, everyday language.
Assignment Requirement: Must use CrewAI agents, not simplified analyzers
Focus: Working CrewAI implementation with proper agent orchestration

## Recent Changes (August 2, 2025)

✓ **CrewAI Multi-Agent System Confirmed Working**
  - All three specialized agents executing sequentially as designed
  - Drug Interaction Specialist: Successfully analyzes all medications and interactions
  - Pharmaceutical Cost Analyst: Calculates costs and identifies savings opportunities  
  - Medical Report Writer: Generates comprehensive patient-friendly reports
  - Individual agent outputs now properly captured and displayed in technical reports

✓ **Frontend Redesign Complete**
  - Clean, modern interface with tabbed navigation
  - Direct parsing of CrewAI reports without external dependencies
  - Color-coded tables for interactions, safety, alternatives, coverage, and costs
  - All 6 tabs now populate with structured data from agent analysis

## System Architecture

### Backend Architecture
- **Framework**: FastAPI with Python
- **Agent System**: CrewAI multi-agent orchestration
- **API Design**: RESTful API with `/run` endpoint for frontend integration
- **Session Management**: Thread-safe memory management with session-based context storage
- **Error Handling**: Comprehensive logging and exception handling throughout

### Agent Architecture
The system employs a hierarchical multi-agent structure:
- **Drug Interaction Specialist**: Analyzes medications for interactions and contraindications using drug lookup and interaction checker tools
- **Pharmaceutical Cost Analyst**: Calculates medication costs, insurance tiers, and identifies cost-saving opportunities
- **Medical Report Writer**: Synthesizes all analysis into comprehensive, patient-friendly reports
- **Sequential Processing**: Agents execute in order with each building on previous results
- **Tool Integration**: Each agent has specialized tools for their domain expertise

### Data Processing Flow
1. Request validation using Pydantic models
2. Session creation with MemoryManager for context storage
3. **CrewAI Sequential Multi-Agent Processing**:
   - Drug Interaction Specialist analyzes all medications and interactions
   - Pharmaceutical Cost Analyst calculates costs and savings opportunities
   - Medical Report Writer synthesizes findings into patient-friendly report
4. Individual agent outputs captured and compiled into technical report
5. Frontend parses results and displays in structured, color-coded tabs

## Key Components

### Core Agents

1. **MedSafeOrchestratorAgent** (`agents/orchestrator.py`)
   - Role: Central workflow coordinator
   - Manages all specialized agents and ensures seamless collaboration
   - Handles task delegation and result aggregation

2. **InteractionScannerAgent** (`agents/interaction_scanner.py`)
   - Role: Drug interaction detection and risk assessment
   - Uses DrugInfoAPI and DrugInteractionGraphTool
   - Provides comprehensive interaction analysis with risk classification

3. **AltDrugRecommenderAgent** (`agents/alt_drug_recommender.py`)
   - Role: Safer medication alternative recommendations
   - Considers therapeutic equivalence and patient-specific factors
   - Maintains efficacy while reducing interaction risks

4. **PatientSafetyCheckerAgent** (`agents/patient_safety_checker.py`)
   - Role: Allergy validation and contraindication checking
   - Uses AllergyFilterTool for cross-sensitivity analysis
   - Ensures patient-specific safety considerations

5. **CoverageCheckerAgent** (`agents/coverage_checker.py`)
   - Role: Insurance coverage and formulary validation
   - Uses FormularyLookupTool for prior authorization requirements
   - Handles step therapy protocols and coverage restrictions

6. **CostEstimatorAgent** (`agents/cost_estimator.py`)
   - Role: Financial impact analysis and cost estimation
   - Uses CostCalculatorTool for comprehensive cost breakdown
   - Identifies cost-saving opportunities and generic alternatives

7. **ReportGeneratorAgent** (`agents/report_generator.py`)
   - Role: Comprehensive report generation
   - Uses FormatterTool for patient-friendly and technical reports
   - Synthesizes all analysis results into actionable insights

### Built-in and Custom Tools

**Built-in Tools** (3):
- **DrugInfoAPI** (`tools/drug_info.py`): Comprehensive drug information retrieval
- **AllergyFilterTool** (`tools/allergy_filter.py`): Allergy checking and cross-sensitivity analysis
- **FormularyLookupTool** (`tools/formulary_lookup.py`): Insurance formulary coverage validation

**Custom Tools** (3):
- **DrugInteractionGraphTool** (`tools/interaction_graph.py`): Graph-based interaction network analysis
- **CostCalculatorTool** (`tools/cost_calculator.py`): Medication cost calculation and financial analysis
- **FormatterTool** (`tools/formatter.py`): Report formatting and data presentation

### Data Models

**Input Models** (`models/input.py`):
- `MedicationRequest`: Comprehensive request validation with medications, allergies, patient data
- `MedicationResponse`: Structured response model for API output
- Pydantic validation with field constraints and examples

### Memory Management

**MemoryManager** (`utils/memory.py`):
- Thread-safe session management with configurable timeouts
- Agent communication channels and message queues
- Context storage for maintaining state across agent interactions
- Session-based memory with automatic cleanup

## Data Flow

1. **Request Processing**: FastAPI receives medication request and validates using Pydantic models
2. **Session Creation**: MemoryManager creates new session with patient context
3. **Agent Orchestration**: OrchestratorAgent initializes workflow and delegates to specialized agents
4. **Parallel Analysis**: Agents work concurrently using their specialized tools:
   - InteractionScanner analyzes drug interactions
   - PatientSafetyChecker validates allergies and contraindications
   - CoverageChecker verifies insurance coverage
   - CostEstimator calculates financial impact
5. **Alternative Recommendations**: AltDrugRecommender suggests safer alternatives
6. **Report Generation**: ReportGeneratorAgent synthesizes all results
7. **Response Delivery**: Formatted response returned to frontend

## External Dependencies

### Core Framework Dependencies
- **FastAPI**: Web framework and API management
- **CrewAI**: Multi-agent orchestration framework
- **Pydantic**: Data validation and serialization
- **Uvicorn**: ASGI server for FastAPI deployment

### Tool Dependencies
- **Threading**: Concurrent processing and thread-safe operations
- **JSON**: Data serialization and configuration management
- **Logging**: Comprehensive system monitoring and debugging
- **UUID**: Session identification and tracking
- **Datetime**: Time-based operations and session management

### Medical Data Sources
- Internal drug interaction databases
- Formulary and insurance coverage databases
- Cost estimation and pricing databases
- Allergy cross-sensitivity patterns

## Deployment Strategy

### Development Setup
- FastAPI development server with hot reload
- Structured logging for debugging and monitoring
- CORS middleware configured for frontend integration
- Health check endpoints for system monitoring

### Production Considerations
- CORS origins should be restricted to specific domains
- Session management with configurable limits and timeouts
- Error handling with appropriate HTTP status codes
- Memory cleanup and resource management
- Agent performance monitoring and optimization

### Integration Points
- **Frontend Integration**: React+Tailwind frontend sends POST requests to `/run` endpoint
- **API Endpoints**: 
  - `/` - Health check
  - `/health` - Detailed system status
  - `/run` - Main medication analysis endpoint
- **Session Management**: Stateful sessions with memory persistence
- **Error Handling**: Comprehensive exception handling with meaningful error messages

The system is designed to handle realistic medical, insurance, and pharmacy use cases with emphasis on patient safety, cost transparency, and clinical accuracy.