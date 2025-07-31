"""
Alternative Drug Recommender Agent - Recommends safer medication alternatives
"""

import logging
from typing import List, Dict, Any
from crewai import Agent
from tools.drug_info import DrugInfoAPI
from utils.memory import MemoryManager

logger = logging.getLogger(__name__)

class AltDrugRecommenderAgent:
    """
    Agent specialized in recommending safer alternative medications
    """
    
    def __init__(self):
        self.memory_manager = MemoryManager()
        self.drug_info_tool = DrugInfoAPI()
        self.setup_agent()
        
    def setup_agent(self):
        """Initialize the alternative drug recommender agent"""
        self.agent = Agent(
            role="Alternative Medication Specialist",
            goal="Recommend safer therapeutic alternatives based on drug interaction analysis and patient safety profiles",
            backstory="""You are a clinical pharmacist with extensive knowledge of therapeutic 
            alternatives and drug substitutions. Your expertise lies in finding safer medication 
            options that maintain therapeutic efficacy while reducing interaction risks and 
            improving patient safety. You consider therapeutic equivalence, dosing considerations, 
            and patient-specific factors when making recommendations.""",
            tools=[self.drug_info_tool],
            verbose=True,
            memory=True
        )
        
    def recommend_alternatives(self, session_id: str) -> Dict[str, Any]:
        """
        Recommend alternative medications based on interaction analysis
        
        Args:
            session_id: Session identifier for memory management
            
        Returns:
            Comprehensive alternative medication recommendations
        """
        try:
            logger.info("Starting alternative medication recommendation analysis")
            
            # Get previous analysis results from memory
            input_data = self.memory_manager.get_context(session_id, "input")
            interaction_data = self.memory_manager.get_context(session_id, "drug_interactions")
            
            if not input_data or not interaction_data:
                raise ValueError("Required analysis data not found in memory")
                
            original_medications = input_data.get("medications", [])
            high_risk_interactions = interaction_data.get("risk_classification", {}).get("high_risk_interactions", [])
            moderate_risk_interactions = interaction_data.get("risk_classification", {}).get("moderate_risk_interactions", [])
            
            # Generate recommendations for problematic medications
            recommendations = self.generate_medication_recommendations(
                original_medications, high_risk_interactions, moderate_risk_interactions
            )
            
            # Validate recommendations for safety and efficacy
            validated_recommendations = self.validate_recommendations(recommendations, original_medications)
            
            # Create recommendation report
            recommendation_report = {
                "original_medications": original_medications,
                "problematic_medications": self.identify_problematic_medications(high_risk_interactions, moderate_risk_interactions),
                "recommendations": validated_recommendations,
                "recommendation_count": len(validated_recommendations),
                "safety_improvements": self.calculate_safety_improvements(validated_recommendations),
                "timestamp": self.memory_manager.get_timestamp()
            }
            
            # Store recommendations in memory
            self.memory_manager.store_context(session_id, "alternative_recommendations", recommendation_report)
            
            logger.info(f"Alternative medication recommendations completed: {len(validated_recommendations)} recommendations generated")
            return recommendation_report
            
        except Exception as e:
            logger.error(f"Error in alternative medication recommendation: {str(e)}")
            error_result = {
                "error": str(e),
                "recommendation_status": "failed"
            }
            self.memory_manager.store_context(session_id, "alternative_recommendations_error", error_result)
            return error_result
            
    def generate_medication_recommendations(self, medications: List[str], 
                                          high_risk: List[Dict], moderate_risk: List[Dict]) -> List[Dict[str, Any]]:
        """
        Generate alternative medication recommendations
        """
        recommendations = []
        problematic_meds = set()
        
        # Identify medications involved in high-risk interactions
        for interaction in high_risk:
            problematic_meds.add(interaction.get("drug1"))
            problematic_meds.add(interaction.get("drug2"))
            
        # Identify medications involved in moderate-risk interactions
        for interaction in moderate_risk:
            problematic_meds.add(interaction.get("drug1"))
            problematic_meds.add(interaction.get("drug2"))
            
        # Generate alternatives for each problematic medication
        for med in problematic_meds:
            if med in medications:  # Only recommend for original medications
                alternatives = self.find_therapeutic_alternatives(med)
                if alternatives:
                    recommendations.append({
                        "original_medication": med,
                        "alternatives": alternatives,
                        "reason": self.get_recommendation_reason(med, high_risk, moderate_risk),
                        "priority": "HIGH" if self.is_in_high_risk_interactions(med, high_risk) else "MODERATE"
                    })
                    
        return recommendations
        
    def find_therapeutic_alternatives(self, medication: str) -> List[Dict[str, Any]]:
        """
        Find therapeutic alternatives for a given medication
        """
        try:
            # Get drug information to understand therapeutic category
            drug_info = self.drug_info_tool.get_drug_info(medication)
            category = drug_info.get("category", "unknown")
            
            # Get alternatives based on therapeutic category
            alternatives_map = self.get_therapeutic_alternatives_map()
            
            med_lower = medication.lower().strip()
            alternatives = []
            
            # Direct medication alternatives
            if med_lower in alternatives_map:
                for alt in alternatives_map[med_lower]:
                    alternatives.append({
                        "name": alt["name"],
                        "therapeutic_class": alt["class"],
                        "dosing_notes": alt.get("dosing", "Standard dosing"),
                        "safety_profile": alt.get("safety", "Generally well tolerated"),
                        "interaction_risk": alt.get("interaction_risk", "LOW"),
                        "therapeutic_equivalence": alt.get("equivalence", "Similar efficacy expected")
                    })
                    
            # Category-based alternatives if no direct matches
            if not alternatives and category != "unknown":
                category_alternatives = self.get_category_alternatives(category)
                for alt in category_alternatives:
                    if alt["name"].lower() != med_lower:  # Don't recommend the same drug
                        alternatives.append(alt)
                        
            return alternatives[:3]  # Limit to top 3 alternatives
            
        except Exception as e:
            logger.warning(f"Error finding alternatives for {medication}: {str(e)}")
            return []
            
    def validate_recommendations(self, recommendations: List[Dict], original_medications: List[str]) -> List[Dict[str, Any]]:
        """
        Validate and enhance recommendations with additional safety checks
        """
        validated_recommendations = []
        
        for rec in recommendations:
            try:
                # Check if alternatives would create new interactions
                validated_alternatives = []
                
                for alt in rec.get("alternatives", []):
                    # Check interaction potential with remaining medications
                    remaining_meds = [m for m in original_medications if m != rec["original_medication"]]
                    interaction_check = self.check_alternative_interactions(alt["name"], remaining_meds)
                    
                    alt["new_interaction_risk"] = interaction_check["risk_level"]
                    alt["interaction_details"] = interaction_check["details"]
                    alt["recommendation_confidence"] = self.calculate_confidence_score(alt, interaction_check)
                    
                    validated_alternatives.append(alt)
                    
                # Sort alternatives by recommendation confidence
                validated_alternatives.sort(key=lambda x: x["recommendation_confidence"], reverse=True)
                
                rec["alternatives"] = validated_alternatives
                rec["validation_status"] = "validated"
                validated_recommendations.append(rec)
                
            except Exception as e:
                logger.warning(f"Error validating recommendation for {rec.get('original_medication')}: {str(e)}")
                rec["validation_status"] = f"validation_error: {str(e)}"
                validated_recommendations.append(rec)
                
        return validated_recommendations
        
    def check_alternative_interactions(self, alternative: str, remaining_medications: List[str]) -> Dict[str, Any]:
        """
        Check potential interactions for an alternative medication
        """
        interaction_risks = []
        max_risk = "LOW"
        
        for med in remaining_medications:
            # Simplified interaction check
            risk = self.estimate_interaction_risk(alternative, med)
            interaction_risks.append({
                "medication": med,
                "risk": risk
            })
            
            if risk == "HIGH":
                max_risk = "HIGH"
            elif risk == "MODERATE" and max_risk != "HIGH":
                max_risk = "MODERATE"
                
        return {
            "risk_level": max_risk,
            "details": interaction_risks
        }
        
    def estimate_interaction_risk(self, drug1: str, drug2: str) -> str:
        """
        Estimate interaction risk between two drugs
        """
        # Simplified risk estimation based on known high-risk combinations
        high_risk_pairs = [
            ("warfarin", "aspirin"),
            ("simvastatin", "gemfibrozil"),
            ("digoxin", "amiodarone")
        ]
        
        drug1_lower = drug1.lower().strip()
        drug2_lower = drug2.lower().strip()
        
        for pair in high_risk_pairs:
            if (drug1_lower in pair and drug2_lower in pair):
                return "HIGH"
                
        # Default to low risk for unknown combinations
        return "LOW"
        
    def calculate_confidence_score(self, alternative: Dict, interaction_check: Dict) -> float:
        """
        Calculate confidence score for an alternative recommendation
        """
        base_score = 0.8  # Base confidence
        
        # Reduce confidence based on interaction risk
        risk_level = interaction_check.get("risk_level", "LOW")
        if risk_level == "HIGH":
            base_score -= 0.4
        elif risk_level == "MODERATE":
            base_score -= 0.2
            
        # Adjust based on alternative's inherent interaction risk
        alt_risk = alternative.get("interaction_risk", "LOW")
        if alt_risk == "HIGH":
            base_score -= 0.3
        elif alt_risk == "MODERATE":
            base_score -= 0.1
            
        return max(0.1, min(1.0, base_score))
        
    def identify_problematic_medications(self, high_risk: List[Dict], moderate_risk: List[Dict]) -> List[str]:
        """
        Identify medications that are involved in problematic interactions
        """
        problematic = set()
        
        for interaction in high_risk + moderate_risk:
            problematic.add(interaction.get("drug1"))
            problematic.add(interaction.get("drug2"))
            
        return list(problematic)
        
    def get_recommendation_reason(self, medication: str, high_risk: List[Dict], moderate_risk: List[Dict]) -> str:
        """
        Get the reason for recommending alternatives
        """
        reasons = []
        
        for interaction in high_risk:
            if medication in [interaction.get("drug1"), interaction.get("drug2")]:
                reasons.append(f"High-risk interaction: {interaction.get('description', 'Significant interaction detected')}")
                
        for interaction in moderate_risk:
            if medication in [interaction.get("drug1"), interaction.get("drug2")]:
                reasons.append(f"Moderate-risk interaction: {interaction.get('description', 'Interaction requires monitoring')}")
                
        return "; ".join(reasons) if reasons else "General safety optimization"
        
    def is_in_high_risk_interactions(self, medication: str, high_risk: List[Dict]) -> bool:
        """
        Check if medication is involved in high-risk interactions
        """
        for interaction in high_risk:
            if medication in [interaction.get("drug1"), interaction.get("drug2")]:
                return True
        return False
        
    def calculate_safety_improvements(self, recommendations: List[Dict]) -> Dict[str, Any]:
        """
        Calculate expected safety improvements from recommendations
        """
        total_recs = len(recommendations)
        high_priority_recs = len([r for r in recommendations if r.get("priority") == "HIGH"])
        
        return {
            "total_recommendations": total_recs,
            "high_priority_changes": high_priority_recs,
            "expected_risk_reduction": f"{min(90, total_recs * 15)}%",
            "safety_score_improvement": f"+{total_recs * 10} points"
        }
        
    def get_therapeutic_alternatives_map(self) -> Dict[str, List[Dict]]:
        """
        Get mapping of medications to their therapeutic alternatives
        """
        return {
            "lipitor": [
                {"name": "Rosuvastatin", "class": "HMG-CoA reductase inhibitor", "interaction_risk": "LOW", "equivalence": "Comparable efficacy"},
                {"name": "Pravastatin", "class": "HMG-CoA reductase inhibitor", "interaction_risk": "LOW", "equivalence": "Similar efficacy, fewer interactions"}
            ],
            "atorvastatin": [
                {"name": "Rosuvastatin", "class": "HMG-CoA reductase inhibitor", "interaction_risk": "LOW", "equivalence": "Comparable efficacy"},
                {"name": "Pravastatin", "class": "HMG-CoA reductase inhibitor", "interaction_risk": "LOW", "equivalence": "Similar efficacy, fewer interactions"}
            ],
            "simvastatin": [
                {"name": "Rosuvastatin", "class": "HMG-CoA reductase inhibitor", "interaction_risk": "LOW", "equivalence": "Superior efficacy"},
                {"name": "Pravastatin", "class": "HMG-CoA reductase inhibitor", "interaction_risk": "LOW", "equivalence": "Similar efficacy, safer profile"}
            ],
            "warfarin": [
                {"name": "Apixaban", "class": "Direct oral anticoagulant", "interaction_risk": "LOW", "equivalence": "Non-inferior, fewer interactions"},
                {"name": "Rivaroxaban", "class": "Direct oral anticoagulant", "interaction_risk": "LOW", "equivalence": "Non-inferior efficacy"}
            ],
            "metformin": [
                {"name": "Empagliflozin", "class": "SGLT2 inhibitor", "interaction_risk": "LOW", "equivalence": "Different mechanism, cardiovascular benefits"},
                {"name": "Sitagliptin", "class": "DPP-4 inhibitor", "interaction_risk": "LOW", "equivalence": "Good alternative for metformin intolerance"}
            ]
        }
        
    def get_category_alternatives(self, category: str) -> List[Dict[str, Any]]:
        """
        Get alternative medications by therapeutic category
        """
        category_map = {
            "statin": [
                {"name": "Rosuvastatin", "class": "HMG-CoA reductase inhibitor", "interaction_risk": "LOW"},
                {"name": "Pravastatin", "class": "HMG-CoA reductase inhibitor", "interaction_risk": "LOW"}
            ],
            "anticoagulant": [
                {"name": "Apixaban", "class": "Direct oral anticoagulant", "interaction_risk": "LOW"},
                {"name": "Rivaroxaban", "class": "Direct oral anticoagulant", "interaction_risk": "LOW"}
            ],
            "diabetes": [
                {"name": "Sitagliptin", "class": "DPP-4 inhibitor", "interaction_risk": "LOW"},
                {"name": "Empagliflozin", "class": "SGLT2 inhibitor", "interaction_risk": "LOW"}
            ]
        }
        
        return category_map.get(category.lower(), [])
