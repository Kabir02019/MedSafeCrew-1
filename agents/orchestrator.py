"""
MedSafe Orchestrator Agent - Controller for the entire medication safety workflow
"""

import logging
from typing import List, Dict, Any
from crewai import Agent, Task, Crew, Process
import asyncio

from agents.interaction_scanner import InteractionScannerAgent
from agents.alt_drug_recommender import AltDrugRecommenderAgent
from agents.patient_safety_checker import PatientSafetyCheckerAgent
from agents.coverage_checker import CoverageCheckerAgent
from agents.cost_estimator import CostEstimatorAgent
from agents.report_generator import ReportGeneratorAgent
from utils.memory import MemoryManager

logger = logging.getLogger(__name__)

class MedSafeOrchestratorAgent:
    """
    Controller agent that orchestrates the entire medication safety workflow
    """
    
    def __init__(self):
        self.memory_manager = MemoryManager()
        self.setup_agent()
        self.setup_specialized_agents()
        
    def setup_agent(self):
        """Initialize the orchestrator agent"""
        self.agent = Agent(
            role="MedSafe Orchestrator",
            goal="Coordinate all medication safety analysis agents to provide comprehensive drug interaction detection, alternative recommendations, and insurance coverage analysis",
            backstory="""You are the lead coordinator for MedSafe AI, a sophisticated medication safety system. 
            Your responsibility is to orchestrate multiple specialized agents to ensure patient safety through 
            comprehensive drug interaction analysis, alternative medication recommendations, allergy filtering, 
            insurance coverage verification, and cost estimation. You ensure all agents work together seamlessly 
            to provide accurate and actionable medication safety insights.""",
            verbose=True,
            allow_delegation=True,
            max_iter=3,
            memory=True
        )
        
    def setup_specialized_agents(self):
        """Initialize all specialized agents"""
        self.interaction_scanner = InteractionScannerAgent()
        self.alt_drug_recommender = AltDrugRecommenderAgent()
        self.patient_safety_checker = PatientSafetyCheckerAgent()
        self.coverage_checker = CoverageCheckerAgent()
        self.cost_estimator = CostEstimatorAgent()
        self.report_generator = ReportGeneratorAgent()
        
    async def orchestrate_analysis(self, medications: List[str], allergies: List[str], session_id: str) -> Dict[str, Any]:
        """
        Orchestrate the complete medication safety analysis workflow
        
        Args:
            medications: List of medication names
            allergies: List of known allergies
            session_id: Session identifier for memory management
            
        Returns:
            Complete analysis results with patient and technical reports
        """
        try:
            logger.info(f"Starting orchestrated analysis for session {session_id}")
            
            # Initialize memory context for this analysis
            self.memory_manager.store_context(session_id, "input", {
                "medications": medications,
                "allergies": allergies,
                "stage": "initialization"
            })
            
            # Define the workflow tasks
            tasks = self.create_workflow_tasks(medications, allergies, session_id)
            
            # Create the crew with all agents
            crew = Crew(
                agents=[
                    self.agent,
                    self.interaction_scanner.agent,
                    self.alt_drug_recommender.agent,
                    self.patient_safety_checker.agent,
                    self.coverage_checker.agent,
                    self.cost_estimator.agent,
                    self.report_generator.agent
                ],
                tasks=tasks,
                process=Process.sequential,
                verbose=True,
                memory=True
            )
            
            # Execute the workflow
            logger.info("Executing multi-agent workflow")
            result = crew.kickoff()
            
            # Process and structure the final results
            final_results = await self.process_final_results(session_id, result)
            
            logger.info(f"Orchestrated analysis completed for session {session_id}")
            return final_results
            
        except Exception as e:
            logger.error(f"Error in orchestrated analysis: {str(e)}")
            self.memory_manager.store_context(session_id, "error", {
                "error_message": str(e),
                "stage": "orchestration_error"
            })
            raise
            
    def create_workflow_tasks(self, medications: List[str], allergies: List[str], session_id: str) -> List[Task]:
        """
        Create the sequence of tasks for the medication safety workflow
        """
        tasks = []
        
        # Task 1: Drug Interaction Scanning
        interaction_task = Task(
            description=f"""Analyze the following medications for potential drug interactions:
            Medications: {', '.join(medications)}
            
            Identify:
            1. High-risk drug interactions
            2. Moderate-risk interactions
            3. Minor interactions
            4. Contraindications
            
            Store results in memory for session {session_id}.""",
            agent=self.interaction_scanner.agent,
            expected_output="Comprehensive drug interaction analysis with risk levels and clinical significance"
        )
        tasks.append(interaction_task)
        
        # Task 2: Alternative Drug Recommendations
        alternative_task = Task(
            description=f"""Based on the interaction analysis results, recommend safer alternative medications:
            Original medications: {', '.join(medications)}
            Session ID: {session_id}
            
            Provide:
            1. Therapeutic equivalents with lower interaction risk
            2. Different medication classes if appropriate
            3. Dosage adjustments if applicable
            4. Rationale for each recommendation""",
            agent=self.alt_drug_recommender.agent,
            expected_output="List of alternative medications with safety profiles and therapeutic rationale"
        )
        tasks.append(alternative_task)
        
        # Task 3: Patient Safety Check with Allergies
        safety_task = Task(
            description=f"""Perform comprehensive safety check considering patient allergies:
            Patient allergies: {', '.join(allergies) if allergies else 'None reported'}
            Session ID: {session_id}
            
            Verify:
            1. Allergy contraindications for original medications
            2. Allergy contraindications for recommended alternatives
            3. Cross-sensitivity risks
            4. Safe medication options""",
            agent=self.patient_safety_checker.agent,
            expected_output="Safety assessment with allergy-filtered medication recommendations"
        )
        tasks.append(safety_task)
        
        # Task 4: Insurance Coverage Check
        coverage_task = Task(
            description=f"""Check insurance coverage and formulary status:
            Session ID: {session_id}
            
            Analyze:
            1. Formulary coverage for original medications
            2. Coverage for recommended alternatives
            3. Prior authorization requirements
            4. Step therapy protocols""",
            agent=self.coverage_checker.agent,
            expected_output="Insurance coverage analysis with formulary status and authorization requirements"
        )
        tasks.append(coverage_task)
        
        # Task 5: Cost Estimation
        cost_task = Task(
            description=f"""Estimate medication costs and patient financial impact:
            Session ID: {session_id}
            
            Calculate:
            1. Monthly out-of-pocket costs for original medications
            2. Costs for recommended alternatives
            3. Potential savings from switching
            4. Cost-effectiveness analysis""",
            agent=self.cost_estimator.agent,
            expected_output="Comprehensive cost analysis with monthly estimates and savings opportunities"
        )
        tasks.append(cost_task)
        
        # Task 6: Report Generation
        report_task = Task(
            description=f"""Generate comprehensive patient and technical reports:
            Session ID: {session_id}
            
            Create:
            1. Patient-friendly summary report
            2. Detailed technical report for healthcare providers
            3. Action items and recommendations
            4. Risk prioritization""",
            agent=self.report_generator.agent,
            expected_output="Final reports in both patient-readable and technical formats"
        )
        tasks.append(report_task)
        
        return tasks
        
    async def process_final_results(self, session_id: str, crew_result: Any) -> Dict[str, Any]:
        """
        Process the final results from the crew execution
        """
        try:
            # Get all stored context from memory
            full_context = self.memory_manager.get_full_context(session_id)
            
            # Extract final reports from the report generator results
            report_data = full_context.get("report_generation", {})
            
            patient_report = report_data.get("patient_report", "Analysis completed successfully.")
            technical_report = report_data.get("technical_report", "Technical analysis completed.")
            
            # If reports are not in memory, extract from crew result
            if not patient_report or patient_report == "Analysis completed successfully.":
                patient_report = self.extract_patient_report_from_result(crew_result, full_context)
            
            if not technical_report or technical_report == "Technical analysis completed.":
                technical_report = self.extract_technical_report_from_result(crew_result, full_context)
            
            # Store final results
            final_results = {
                "patient_report": patient_report,
                "technical_report": technical_report,
                "session_context": full_context,
                "crew_result": str(crew_result)
            }
            
            self.memory_manager.store_context(session_id, "final_results", final_results)
            
            return final_results
            
        except Exception as e:
            logger.error(f"Error processing final results: {str(e)}")
            return {
                "patient_report": f"Analysis completed with some limitations. Error: {str(e)}",
                "technical_report": f"Technical analysis encountered an error: {str(e)}",
                "session_context": {},
                "crew_result": str(crew_result) if crew_result else "No result"
            }
            
    def extract_patient_report_from_result(self, crew_result: Any, context: Dict) -> str:
        """Extract patient-friendly report from crew results"""
        try:
            # Build patient report from available context
            interactions = context.get("drug_interactions", {})
            alternatives = context.get("alternative_recommendations", {})
            safety = context.get("patient_safety", {})
            coverage = context.get("insurance_coverage", {})
            costs = context.get("cost_estimation", {})
            
            report_parts = ["MEDICATION SAFETY ANALYSIS REPORT\n"]
            
            if interactions:
                report_parts.append("🔍 DRUG INTERACTION FINDINGS:")
                report_parts.append(f"We found potential interactions that require attention.")
                
            if alternatives:
                report_parts.append("\n💊 RECOMMENDED ALTERNATIVES:")
                report_parts.append("Based on safety analysis, we recommend considering alternative medications.")
                
            if safety:
                report_parts.append("\n🛡️ ALLERGY SAFETY:")
                report_parts.append("Your medication list has been checked against your known allergies.")
                
            if coverage:
                report_parts.append("\n💳 INSURANCE COVERAGE:")
                report_parts.append("We've checked your insurance formulary for coverage information.")
                
            if costs:
                report_parts.append("\n💰 COST ANALYSIS:")
                report_parts.append("Monthly cost estimates have been calculated for your medications.")
                
            report_parts.append("\n📋 NEXT STEPS:")
            report_parts.append("Please discuss these findings with your healthcare provider before making any medication changes.")
            
            return "\n".join(report_parts)
            
        except Exception as e:
            return f"Patient report generation encountered an error: {str(e)}"
            
    def extract_technical_report_from_result(self, crew_result: Any, context: Dict) -> str:
        """Extract technical report from crew results"""
        try:
            # Build technical report from available context
            report_parts = ["TECHNICAL MEDICATION ANALYSIS REPORT\n"]
            
            # Add each analysis section
            for section_name, section_data in context.items():
                if section_name not in ["input", "final_results", "error"]:
                    report_parts.append(f"\n{section_name.upper().replace('_', ' ')}:")
                    report_parts.append(f"{section_data}")
            
            # Add crew execution details
            report_parts.append(f"\nCREW EXECUTION RESULT:")
            report_parts.append(str(crew_result))
            
            return "\n".join(report_parts)
            
        except Exception as e:
            return f"Technical report generation encountered an error: {str(e)}"
