"""
Drug Interaction Scanner Agent - Detects harmful drug interactions
"""

import logging
from typing import List, Dict, Any
from crewai import Agent
from tools.drug_info import DrugInfoAPI
from tools.interaction_graph import DrugInteractionGraphTool
from utils.memory import MemoryManager

logger = logging.getLogger(__name__)

class InteractionScannerAgent:
    """
    Agent specialized in detecting drug interactions and assessing risk levels
    """
    
    def __init__(self):
        self.memory_manager = MemoryManager()
        self.drug_info_tool = DrugInfoAPI()
        self.interaction_graph_tool = DrugInteractionGraphTool()
        self.setup_agent()
        
    def setup_agent(self):
        """Initialize the interaction scanner agent"""
        self.agent = Agent(
            role="Drug Interaction Specialist",
            goal="Identify and assess all potential drug interactions with accurate risk classification",
            backstory="""You are a specialized pharmacologist with expertise in drug interactions. 
            Your role is to systematically analyze medication combinations to identify potential 
            interactions, assess their clinical significance, and classify risk levels. You use 
            advanced interaction databases and graph analysis to ensure comprehensive coverage 
            of all possible drug-drug interactions.""",
            tools=[self.drug_info_tool, self.interaction_graph_tool],
            verbose=True,
            memory=True
        )
        
    def analyze_interactions(self, medications: List[str], session_id: str) -> Dict[str, Any]:
        """
        Analyze drug interactions for the given medication list
        
        Args:
            medications: List of medication names
            session_id: Session identifier for memory management
            
        Returns:
            Comprehensive interaction analysis results
        """
        try:
            logger.info(f"Starting drug interaction analysis for {len(medications)} medications")
            
            # Get detailed drug information for each medication
            drug_details = {}
            for med in medications:
                try:
                    drug_info = self.drug_info_tool.get_drug_info(med)
                    drug_details[med] = drug_info
                except Exception as e:
                    logger.warning(f"Could not retrieve info for {med}: {str(e)}")
                    drug_details[med] = {"name": med, "category": "unknown", "mechanisms": []}
            
            # Perform pairwise interaction analysis
            interactions = self.perform_pairwise_analysis(medications, drug_details)
            
            # Use interaction graph tool for comprehensive analysis
            graph_analysis = self.interaction_graph_tool.analyze_interaction_network(medications)
            
            # Classify risk levels
            risk_classification = self.classify_interaction_risks(interactions, graph_analysis)
            
            # Compile results
            analysis_results = {
                "medications_analyzed": medications,
                "drug_details": drug_details,
                "pairwise_interactions": interactions,
                "network_analysis": graph_analysis,
                "risk_classification": risk_classification,
                "high_risk_count": len([i for i in interactions if i.get("risk_level") == "HIGH"]),
                "moderate_risk_count": len([i for i in interactions if i.get("risk_level") == "MODERATE"]),
                "timestamp": self.memory_manager.get_timestamp()
            }
            
            # Store results in memory
            self.memory_manager.store_context(session_id, "drug_interactions", analysis_results)
            
            logger.info(f"Drug interaction analysis completed: {len(interactions)} interactions found")
            return analysis_results
            
        except Exception as e:
            logger.error(f"Error in drug interaction analysis: {str(e)}")
            error_result = {
                "error": str(e),
                "medications_analyzed": medications,
                "analysis_status": "failed"
            }
            self.memory_manager.store_context(session_id, "drug_interactions_error", error_result)
            return error_result
            
    def perform_pairwise_analysis(self, medications: List[str], drug_details: Dict) -> List[Dict[str, Any]]:
        """
        Perform pairwise interaction analysis between all medication combinations
        """
        interactions = []
        
        for i, med1 in enumerate(medications):
            for j, med2 in enumerate(medications[i+1:], i+1):
                try:
                    # Check for known interactions between med1 and med2
                    interaction = self.check_drug_pair_interaction(
                        med1, med2, 
                        drug_details.get(med1, {}), 
                        drug_details.get(med2, {})
                    )
                    
                    if interaction:
                        interactions.append(interaction)
                        
                except Exception as e:
                    logger.warning(f"Error analyzing interaction between {med1} and {med2}: {str(e)}")
                    
        return interactions
        
    def check_drug_pair_interaction(self, drug1: str, drug2: str, 
                                  drug1_info: Dict, drug2_info: Dict) -> Dict[str, Any]:
        """
        Check for interactions between a specific pair of drugs
        """
        # Get drug categories and mechanisms
        drug1_category = drug1_info.get("category", "unknown")
        drug2_category = drug2_info.get("category", "unknown")
        drug1_mechanisms = drug1_info.get("mechanisms", [])
        drug2_mechanisms = drug2_info.get("mechanisms", [])
        
        # Check for known high-risk combinations
        high_risk_pairs = self.get_high_risk_combinations()
        moderate_risk_pairs = self.get_moderate_risk_combinations()
        
        # Normalize drug names for comparison
        drug1_norm = drug1.lower().strip()
        drug2_norm = drug2.lower().strip()
        
        interaction = None
        
        # Check high-risk interactions
        for risk_pair in high_risk_pairs:
            if self.match_drug_pair(drug1_norm, drug2_norm, risk_pair):
                interaction = {
                    "drug1": drug1,
                    "drug2": drug2,
                    "risk_level": "HIGH",
                    "interaction_type": risk_pair["type"],
                    "description": risk_pair["description"],
                    "mechanism": risk_pair["mechanism"],
                    "clinical_significance": "Major - contraindicated or requires immediate attention"
                }
                break
                
        # Check moderate-risk interactions if no high-risk found
        if not interaction:
            for risk_pair in moderate_risk_pairs:
                if self.match_drug_pair(drug1_norm, drug2_norm, risk_pair):
                    interaction = {
                        "drug1": drug1,
                        "drug2": drug2,
                        "risk_level": "MODERATE",
                        "interaction_type": risk_pair["type"],
                        "description": risk_pair["description"],
                        "mechanism": risk_pair["mechanism"],
                        "clinical_significance": "Moderate - monitor closely or consider alternatives"
                    }
                    break
                    
        # Check for mechanism-based interactions
        if not interaction:
            mechanism_interaction = self.check_mechanism_interactions(
                drug1, drug2, drug1_mechanisms, drug2_mechanisms
            )
            if mechanism_interaction:
                interaction = mechanism_interaction
                
        return interaction
        
    def match_drug_pair(self, drug1: str, drug2: str, risk_pair: Dict) -> bool:
        """Check if two drugs match a risk pair definition"""
        pair_drugs = [d.lower().strip() for d in risk_pair["drugs"]]
        return (drug1 in pair_drugs and drug2 in pair_drugs) or \
               (drug2 in pair_drugs and drug1 in pair_drugs)
               
    def check_mechanism_interactions(self, drug1: str, drug2: str, 
                                   mechanisms1: List[str], mechanisms2: List[str]) -> Dict[str, Any]:
        """Check for interactions based on drug mechanisms"""
        # Look for overlapping mechanisms that could cause interactions
        common_mechanisms = set(mechanisms1) & set(mechanisms2)
        
        if common_mechanisms:
            return {
                "drug1": drug1,
                "drug2": drug2,
                "risk_level": "LOW",
                "interaction_type": "mechanism_overlap",
                "description": f"Potential interaction due to shared mechanisms: {', '.join(common_mechanisms)}",
                "mechanism": list(common_mechanisms)[0],
                "clinical_significance": "Minor - monitor for additive effects"
            }
            
        return None
        
    def classify_interaction_risks(self, interactions: List[Dict], graph_analysis: Dict) -> Dict[str, Any]:
        """Classify and prioritize interaction risks"""
        risk_summary = {
            "high_risk_interactions": [i for i in interactions if i.get("risk_level") == "HIGH"],
            "moderate_risk_interactions": [i for i in interactions if i.get("risk_level") == "MODERATE"],
            "low_risk_interactions": [i for i in interactions if i.get("risk_level") == "LOW"],
            "overall_risk_score": self.calculate_overall_risk_score(interactions),
            "priority_actions": self.generate_priority_actions(interactions),
            "network_complexity": graph_analysis.get("complexity_score", 0)
        }
        
        return risk_summary
        
    def calculate_overall_risk_score(self, interactions: List[Dict]) -> float:
        """Calculate an overall risk score for the medication combination"""
        score = 0.0
        
        for interaction in interactions:
            risk_level = interaction.get("risk_level", "LOW")
            if risk_level == "HIGH":
                score += 10.0
            elif risk_level == "MODERATE":
                score += 5.0
            elif risk_level == "LOW":
                score += 1.0
                
        return min(score, 100.0)  # Cap at 100
        
    def generate_priority_actions(self, interactions: List[Dict]) -> List[str]:
        """Generate priority actions based on identified interactions"""
        actions = []
        
        high_risk = [i for i in interactions if i.get("risk_level") == "HIGH"]
        moderate_risk = [i for i in interactions if i.get("risk_level") == "MODERATE"]
        
        if high_risk:
            actions.append("URGENT: Review high-risk drug interactions immediately")
            for interaction in high_risk:
                actions.append(f"Consider discontinuing or replacing {interaction['drug1']} or {interaction['drug2']}")
                
        if moderate_risk:
            actions.append("IMPORTANT: Monitor moderate-risk interactions closely")
            for interaction in moderate_risk:
                actions.append(f"Monitor for signs of interaction between {interaction['drug1']} and {interaction['drug2']}")
                
        if not high_risk and not moderate_risk:
            actions.append("GOOD: No major drug interactions detected")
            
        return actions
        
    def get_high_risk_combinations(self) -> List[Dict]:
        """Get known high-risk drug combinations"""
        return [
            {
                "drugs": ["warfarin", "aspirin"],
                "type": "bleeding_risk",
                "description": "Increased risk of major bleeding",
                "mechanism": "anticoagulant_synergy"
            },
            {
                "drugs": ["simvastatin", "gemfibrozil"],
                "type": "myopathy_risk",
                "description": "Increased risk of muscle damage and rhabdomyolysis",
                "mechanism": "cyp_inhibition"
            },
            {
                "drugs": ["metformin", "contrast_dye"],
                "type": "lactic_acidosis",
                "description": "Risk of lactic acidosis",
                "mechanism": "renal_impairment"
            },
            {
                "drugs": ["digoxin", "amiodarone"],
                "type": "toxicity_risk",
                "description": "Increased digoxin levels and toxicity risk",
                "mechanism": "p_glycoprotein_inhibition"
            }
        ]
        
    def get_moderate_risk_combinations(self) -> List[Dict]:
        """Get known moderate-risk drug combinations"""
        return [
            {
                "drugs": ["lisinopril", "potassium"],
                "type": "hyperkalemia",
                "description": "Risk of elevated potassium levels",
                "mechanism": "potassium_retention"
            },
            {
                "drugs": ["metformin", "furosemide"],
                "type": "efficacy_reduction",
                "description": "Potential reduction in metformin effectiveness",
                "mechanism": "glucose_metabolism"
            },
            {
                "drugs": ["atorvastatin", "amlodipine"],
                "type": "increased_exposure",
                "description": "Increased statin exposure and myopathy risk",
                "mechanism": "cyp3a4_inhibition"
            }
        ]
