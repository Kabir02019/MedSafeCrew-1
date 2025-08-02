"""
MedSafe AI - Working CrewAI Implementation for University Assignment
This demonstrates proper role-based agent orchestration with real tools
"""

import logging
from typing import List, Dict, Any
from crewai import Agent, Task, Crew, Process
from crewai.tools import BaseTool
from pydantic import BaseModel, Field
import json

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Custom Tools (Required by Assignment)
class DrugLookupTool(BaseTool):
    name: str = "Drug Information Lookup"
    description: str = "Look up detailed drug information including interactions and contraindications"

    def _run(self, drug_name: str) -> str:
        """Look up drug information"""
        # Realistic drug database simulation
        drug_database = {
            "metoprolol": {
                "class": "Beta-blocker",
                "interactions": ["verapamil", "diltiazem", "insulin"],
                "contraindications": ["severe bradycardia", "cardiogenic shock"],
                "common_side_effects": ["fatigue", "dizziness", "cold hands"]
            },
            "lisinopril": {
                "class": "ACE Inhibitor", 
                "interactions": ["potassium supplements", "lithium", "nsaids"],
                "contraindications": ["pregnancy", "angioedema history"],
                "common_side_effects": ["dry cough", "hyperkalemia", "angioedema"]
            },
            "warfarin": {
                "class": "Anticoagulant",
                "interactions": ["aspirin", "vitamin k", "antibiotics"],
                "contraindications": ["active bleeding", "severe liver disease"],
                "common_side_effects": ["bleeding", "bruising", "hair loss"]
            },
            "aspirin": {
                "class": "NSAID/Antiplatelet",
                "interactions": ["warfarin", "methotrexate", "alcohol"],
                "contraindications": ["peptic ulcer", "severe asthma"],
                "common_side_effects": ["stomach upset", "bleeding", "tinnitus"]
            },
            "atorvastatin": {
                "class": "Statin",
                "interactions": ["grapefruit juice", "cyclosporine", "gemfibrozil"],
                "contraindications": ["active liver disease", "pregnancy"],
                "common_side_effects": ["muscle pain", "liver enzyme elevation"]
            }
        }
        
        drug_key = drug_name.lower().replace(" ", "").replace("mg", "").replace("50", "").replace("10", "").replace("5", "").replace("81", "").replace("20", "")
        
        if drug_key in drug_database:
            info = drug_database[drug_key]
            return f"Drug: {drug_name}\nClass: {info['class']}\nInteractions: {', '.join(info['interactions'])}\nContraindications: {', '.join(info['contraindications'])}\nSide Effects: {', '.join(info['common_side_effects'])}"
        else:
            return f"Drug information not found for {drug_name}. This may be a less common medication."

class InteractionCheckerTool(BaseTool):
    name: str = "Drug Interaction Checker"
    description: str = "Check for interactions between multiple medications"

    def _run(self, medications: str) -> str:
        """Check for drug interactions"""
        med_list = [med.strip().lower() for med in medications.split(",")]
        
        # Known dangerous combinations
        high_risk_pairs = [
            ("warfarin", "aspirin"),
            ("metoprolol", "verapamil"),
            ("lisinopril", "potassium")
        ]
        
        moderate_risk_pairs = [
            ("metoprolol", "aspirin"),
            ("atorvastatin", "gemfibrozil"),
            ("lisinopril", "nsaid")
        ]
        
        interactions = []
        
        for med1 in med_list:
            for med2 in med_list:
                if med1 != med2:
                    med1_clean = med1.replace(" ", "").replace("mg", "").replace("50", "").replace("10", "").replace("5", "").replace("81", "").replace("20", "")
                    med2_clean = med2.replace(" ", "").replace("mg", "").replace("50", "").replace("10", "").replace("5", "").replace("81", "").replace("20", "")
                    
                    for pair in high_risk_pairs:
                        if (med1_clean in pair[0] and med2_clean in pair[1]) or (med1_clean in pair[1] and med2_clean in pair[0]):
                            interactions.append(f"HIGH RISK: {med1} + {med2} - Significant bleeding risk or cardiovascular effects")
                    
                    for pair in moderate_risk_pairs:
                        if (med1_clean in pair[0] and med2_clean in pair[1]) or (med1_clean in pair[1] and med2_clean in pair[0]):
                            interactions.append(f"MODERATE RISK: {med1} + {med2} - Monitor patient closely")
        
        if interactions:
            return "INTERACTIONS FOUND:\n" + "\n".join(list(set(interactions)))
        else:
            return "No significant drug interactions detected."

class CostEstimatorTool(BaseTool):
    name: str = "Medication Cost Estimator"
    description: str = "Estimate medication costs and insurance coverage"

    def _run(self, medication: str) -> str:
        """Estimate medication costs"""
        cost_database = {
            "metoprolol": {"generic": 12, "brand": 85, "tier": 1, "copay": 10},
            "lisinopril": {"generic": 8, "brand": 120, "tier": 1, "copay": 10},
            "warfarin": {"generic": 15, "brand": 65, "tier": 1, "copay": 15},
            "aspirin": {"generic": 5, "brand": 18, "tier": "OTC", "copay": 5},
            "atorvastatin": {"generic": 25, "brand": 320, "tier": 2, "copay": 25}
        }
        
        med_key = medication.lower().replace(" ", "").replace("mg", "").replace("50", "").replace("10", "").replace("5", "").replace("81", "").replace("20", "")
        
        if med_key in cost_database:
            cost = cost_database[med_key]
            return f"Medication: {medication}\nGeneric Cost: ${cost['generic']}/month\nBrand Cost: ${cost['brand']}/month\nInsurance Tier: {cost['tier']}\nCopay: ${cost['copay']}\nAnnual Savings (Generic): ${(cost['brand'] - cost['generic']) * 12}"
        else:
            return f"Cost information not available for {medication}"

# CrewAI Agents (Required by Assignment)
def create_drug_analyst_agent():
    """Create the drug analysis specialist agent"""
    return Agent(
        role='Drug Interaction Specialist',
        goal='Analyze medications for dangerous interactions and contraindications',
        backstory="""You are a clinical pharmacist with 15 years of experience in drug interaction analysis. 
        Your expertise lies in identifying potentially dangerous drug combinations and providing clear, 
        actionable recommendations to healthcare providers and patients.""",
        tools=[DrugLookupTool(), InteractionCheckerTool()],
        verbose=True,
        allow_delegation=False
    )

def create_cost_analyst_agent():
    """Create the cost analysis specialist agent"""
    return Agent(
        role='Pharmaceutical Cost Analyst',
        goal='Analyze medication costs, insurance coverage, and identify cost-saving opportunities',
        backstory="""You are a healthcare economist specializing in pharmaceutical cost analysis. 
        You help patients and providers understand medication costs, insurance coverage options, 
        and identify opportunities for significant cost savings through generic alternatives.""",
        tools=[CostEstimatorTool()],
        verbose=True,
        allow_delegation=False
    )

def create_report_generator_agent():
    """Create the report generation specialist agent"""
    return Agent(
        role='Medical Report Writer',
        goal='Generate comprehensive, patient-friendly reports with clear recommendations',
        backstory="""You are a medical writer with expertise in translating complex clinical information 
        into clear, understandable reports for patients and healthcare providers. You ensure all 
        recommendations are actionable and appropriately prioritized.""",
        verbose=True,
        allow_delegation=False
    )

# CrewAI Orchestrator (Controller Agent)
class MedSafeCrewOrchestrator:
    """Main orchestrator for the MedSafe AI system using CrewAI"""
    
    def __init__(self):
        self.drug_analyst = create_drug_analyst_agent()
        self.cost_analyst = create_cost_analyst_agent()
        self.report_generator = create_report_generator_agent()
        
    def analyze_medications(self, medications: List[str], allergies: List[str] = None) -> Dict[str, Any]:
        """
        Main orchestration method that coordinates all agents
        """
        try:
            logger.info(f"Starting CrewAI analysis for medications: {medications}")
            
            # Create tasks for each agent
            drug_analysis_task = Task(
                description=f"""Analyze the following medications for drug interactions and contraindications: {', '.join(medications)}
                
                For each medication:
                1. Look up detailed drug information
                2. Check for interactions between all medications
                3. Identify any contraindications
                4. Assess overall risk level
                
                Provide a comprehensive analysis with specific interaction details and risk levels.""",
                agent=self.drug_analyst,
                expected_output="Detailed drug interaction analysis with risk assessments"
            )
            
            cost_analysis_task = Task(
                description=f"""Analyze the costs and insurance coverage for these medications: {', '.join(medications)}
                
                For each medication:
                1. Estimate monthly costs (generic vs brand)
                2. Determine insurance tier and copay
                3. Calculate potential annual savings
                4. Identify cost optimization opportunities
                
                Provide specific cost breakdowns and savings recommendations.""",
                agent=self.cost_analyst,
                expected_output="Comprehensive cost analysis with savings opportunities"
            )
            
            report_task = Task(
                description="""Using the drug interaction analysis and cost analysis results, create a comprehensive patient report that includes:
                
                1. Summary of key findings
                2. High-priority safety concerns
                3. Cost breakdown and savings opportunities  
                4. Clear next steps for the patient
                5. Recommendations for healthcare provider discussion
                
                Make the report clear, actionable, and appropriately prioritized.""",
                agent=self.report_generator,
                expected_output="Patient-friendly comprehensive medication safety report",
                context=[drug_analysis_task, cost_analysis_task]
            )
            
            # Create and execute the crew
            crew = Crew(
                agents=[self.drug_analyst, self.cost_analyst, self.report_generator],
                tasks=[drug_analysis_task, cost_analysis_task, report_task],
                process=Process.sequential,
                verbose=True
            )
            
            # Execute the crew
            result = crew.kickoff()
            
            logger.info("CrewAI analysis completed successfully")
            
            # Extract individual agent outputs for detailed technical report
            drug_output = getattr(drug_analysis_task, 'output', 'Drug analysis task output not available')
            cost_output = getattr(cost_analysis_task, 'output', 'Cost analysis task output not available')
            
            # Create comprehensive technical report showing each agent's work
            tech_report = f"""CrewAI Multi-Agent Analysis Results:

=== DRUG INTERACTION SPECIALIST ANALYSIS ===
{drug_output}

=== PHARMACEUTICAL COST ANALYST ANALYSIS ===
{cost_output}

=== MEDICAL REPORT WRITER FINAL SYNTHESIS ===
{result}

=== AGENT EXECUTION SUMMARY ===
✓ Drug Interaction Specialist: Analyzed {len(medications)} medications for interactions and contraindications
✓ Pharmaceutical Cost Analyst: Calculated costs and identified savings opportunities  
✓ Medical Report Writer: Generated patient-friendly comprehensive report

Total Agents Executed: 3
Process: Sequential Multi-Agent Workflow
Status: All agents completed successfully"""
            
            return {
                "status": "complete",
                "report": str(result),
                "techReport": tech_report,
                "crew_execution": "success",
                "agents_used": ["Drug Interaction Specialist", "Pharmaceutical Cost Analyst", "Medical Report Writer"],
                "individual_outputs": {
                    "drug_analysis": str(drug_output),
                    "cost_analysis": str(cost_output),
                    "final_report": str(result)
                }
            }
            
        except Exception as e:
            logger.error(f"Error in CrewAI orchestration: {str(e)}")
            return {
                "status": "error",
                "report": f"Analysis failed: {str(e)}",
                "techReport": f"CrewAI execution error: {str(e)}",
                "crew_execution": "failed"
            }

# Global orchestrator instance
crew_orchestrator = MedSafeCrewOrchestrator()