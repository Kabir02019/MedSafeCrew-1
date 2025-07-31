"""
Patient Safety Checker Agent - Validates medication safety against allergies and contraindications
"""

import logging
from typing import List, Dict, Any
from crewai import Agent
from tools.allergy_filter import AllergyFilterTool
from tools.drug_info import DrugInfoAPI
from utils.memory import MemoryManager

logger = logging.getLogger(__name__)

class PatientSafetyCheckerAgent:
    """
    Agent specialized in patient safety validation including allergy checking and contraindications
    """
    
    def __init__(self):
        self.memory_manager = MemoryManager()
        self.allergy_filter_tool = AllergyFilterTool()
        self.drug_info_tool = DrugInfoAPI()
        self.setup_agent()
        
    def setup_agent(self):
        """Initialize the patient safety checker agent"""
        self.agent = Agent(
            role="Patient Safety Specialist",
            goal="Ensure all medication recommendations are safe for the patient by checking allergies, contraindications, and patient-specific risk factors",
            backstory="""You are a clinical safety pharmacist with specialized training in 
            patient safety and allergy management. Your primary responsibility is to validate 
            all medication recommendations against patient allergies, drug sensitivities, and 
            contraindications. You have extensive knowledge of cross-sensitivities, allergy 
            patterns, and patient-specific safety considerations.""",
            tools=[self.allergy_filter_tool, self.drug_info_tool],
            verbose=True,
            memory=True
        )
        
    def validate_patient_safety(self, session_id: str) -> Dict[str, Any]:
        """
        Validate patient safety for all medications and recommendations
        
        Args:
            session_id: Session identifier for memory management
            
        Returns:
            Comprehensive patient safety validation results
        """
        try:
            logger.info("Starting comprehensive patient safety validation")
            
            # Get previous analysis results from memory
            input_data = self.memory_manager.get_context(session_id, "input")
            recommendations_data = self.memory_manager.get_context(session_id, "alternative_recommendations")
            
            if not input_data:
                raise ValueError("Patient input data not found in memory")
                
            original_medications = input_data.get("medications", [])
            patient_allergies = input_data.get("allergies", [])
            recommendations = recommendations_data.get("recommendations", []) if recommendations_data else []
            
            # Validate original medications against allergies
            original_safety = self.validate_medications_against_allergies(original_medications, patient_allergies)
            
            # Validate recommended alternatives against allergies
            alternatives_safety = self.validate_alternatives_against_allergies(recommendations, patient_allergies)
            
            # Check for contraindications and warnings
            contraindications_check = self.check_contraindications(original_medications, recommendations)
            
            # Perform cross-sensitivity analysis
            cross_sensitivity = self.analyze_cross_sensitivities(patient_allergies, original_medications, recommendations)
            
            # Generate safety recommendations
            safety_recommendations = self.generate_safety_recommendations(
                original_safety, alternatives_safety, contraindications_check, cross_sensitivity
            )
            
            # Compile safety report
            safety_report = {
                "patient_allergies": patient_allergies,
                "original_medications_safety": original_safety,
                "alternatives_safety": alternatives_safety,
                "contraindications": contraindications_check,
                "cross_sensitivity_analysis": cross_sensitivity,
                "safety_recommendations": safety_recommendations,
                "overall_safety_score": self.calculate_safety_score(original_safety, alternatives_safety),
                "critical_alerts": self.generate_critical_alerts(original_safety, alternatives_safety, contraindications_check),
                "timestamp": self.memory_manager.get_timestamp()
            }
            
            # Store safety validation in memory
            self.memory_manager.store_context(session_id, "patient_safety", safety_report)
            
            logger.info("Patient safety validation completed successfully")
            return safety_report
            
        except Exception as e:
            logger.error(f"Error in patient safety validation: {str(e)}")
            error_result = {
                "error": str(e),
                "safety_validation_status": "failed"
            }
            self.memory_manager.store_context(session_id, "patient_safety_error", error_result)
            return error_result
            
    def validate_medications_against_allergies(self, medications: List[str], allergies: List[str]) -> Dict[str, Any]:
        """
        Validate original medications against patient allergies
        """
        validation_results = {
            "safe_medications": [],
            "unsafe_medications": [],
            "caution_medications": [],
            "allergy_conflicts": []
        }
        
        for medication in medications:
            try:
                # Use allergy filter tool to check safety
                allergy_check = self.allergy_filter_tool.check_medication_allergies(medication, allergies)
                
                if allergy_check["is_safe"]:
                    if allergy_check.get("requires_caution", False):
                        validation_results["caution_medications"].append({
                            "medication": medication,
                            "caution_reason": allergy_check.get("caution_reason", "General caution advised"),
                            "monitoring_required": allergy_check.get("monitoring", "Standard monitoring")
                        })
                    else:
                        validation_results["safe_medications"].append(medication)
                else:
                    validation_results["unsafe_medications"].append({
                        "medication": medication,
                        "conflicting_allergies": allergy_check.get("conflicting_allergies", []),
                        "severity": allergy_check.get("severity", "moderate"),
                        "recommendation": "Discontinue immediately"
                    })
                    
                    # Record specific allergy conflicts
                    for allergy in allergy_check.get("conflicting_allergies", []):
                        validation_results["allergy_conflicts"].append({
                            "medication": medication,
                            "allergy": allergy,
                            "conflict_type": allergy_check.get("conflict_type", "direct"),
                            "severity": allergy_check.get("severity", "moderate")
                        })
                        
            except Exception as e:
                logger.warning(f"Error validating {medication} against allergies: {str(e)}")
                validation_results["caution_medications"].append({
                    "medication": medication,
                    "caution_reason": f"Validation error: {str(e)}",
                    "monitoring_required": "Enhanced monitoring due to validation uncertainty"
                })
                
        return validation_results
        
    def validate_alternatives_against_allergies(self, recommendations: List[Dict], allergies: List[str]) -> Dict[str, Any]:
        """
        Validate recommended alternatives against patient allergies
        """
        alternatives_validation = {}
        
        for recommendation in recommendations:
            original_med = recommendation.get("original_medication")
            alternatives = recommendation.get("alternatives", [])
            
            validated_alternatives = []
            
            for alternative in alternatives:
                alt_name = alternative.get("name")
                try:
                    # Check alternative against allergies
                    allergy_check = self.allergy_filter_tool.check_medication_allergies(alt_name, allergies)
                    
                    alternative["allergy_safe"] = allergy_check["is_safe"]
                    alternative["allergy_cautions"] = allergy_check.get("caution_reason", "")
                    alternative["conflicting_allergies"] = allergy_check.get("conflicting_allergies", [])
                    alternative["safety_score"] = self.calculate_alternative_safety_score(allergy_check)
                    
                    validated_alternatives.append(alternative)
                    
                except Exception as e:
                    logger.warning(f"Error validating alternative {alt_name}: {str(e)}")
                    alternative["allergy_safe"] = False
                    alternative["allergy_cautions"] = f"Validation error: {str(e)}"
                    alternative["safety_score"] = 0.0
                    validated_alternatives.append(alternative)
                    
            # Sort alternatives by safety score
            validated_alternatives.sort(key=lambda x: x.get("safety_score", 0), reverse=True)
            
            alternatives_validation[original_med] = validated_alternatives
            
        return alternatives_validation
        
    def check_contraindications(self, original_medications: List[str], recommendations: List[Dict]) -> Dict[str, Any]:
        """
        Check for contraindications in medications and alternatives
        """
        contraindications = {
            "original_medications": {},
            "recommended_alternatives": {},
            "general_warnings": []
        }
        
        # Check original medications
        for medication in original_medications:
            try:
                drug_info = self.drug_info_tool.get_drug_info(medication)
                contraindications_list = drug_info.get("contraindications", [])
                warnings = drug_info.get("warnings", [])
                
                if contraindications_list or warnings:
                    contraindications["original_medications"][medication] = {
                        "contraindications": contraindications_list,
                        "warnings": warnings,
                        "severity": self.assess_contraindication_severity(contraindications_list)
                    }
                    
            except Exception as e:
                logger.warning(f"Error checking contraindications for {medication}: {str(e)}")
                
        # Check recommended alternatives
        for recommendation in recommendations:
            original_med = recommendation.get("original_medication")
            alternatives = recommendation.get("alternatives", [])
            
            alt_contraindications = {}
            
            for alternative in alternatives:
                alt_name = alternative.get("name")
                try:
                    drug_info = self.drug_info_tool.get_drug_info(alt_name)
                    contraindications_list = drug_info.get("contraindications", [])
                    warnings = drug_info.get("warnings", [])
                    
                    alt_contraindications[alt_name] = {
                        "contraindications": contraindications_list,
                        "warnings": warnings,
                        "severity": self.assess_contraindication_severity(contraindications_list)
                    }
                    
                except Exception as e:
                    logger.warning(f"Error checking contraindications for alternative {alt_name}: {str(e)}")
                    
            if alt_contraindications:
                contraindications["recommended_alternatives"][original_med] = alt_contraindications
                
        return contraindications
        
    def analyze_cross_sensitivities(self, allergies: List[str], original_medications: List[str], 
                                  recommendations: List[Dict]) -> Dict[str, Any]:
        """
        Analyze potential cross-sensitivities between allergies and medications
        """
        cross_sensitivity_analysis = {
            "potential_cross_reactions": [],
            "high_risk_patterns": [],
            "monitoring_recommendations": []
        }
        
        # Known cross-sensitivity patterns
        cross_sensitivity_patterns = self.get_cross_sensitivity_patterns()
        
        all_medications = original_medications.copy()
        
        # Add alternatives to medication list
        for rec in recommendations:
            for alt in rec.get("alternatives", []):
                all_medications.append(alt.get("name"))
                
        # Check each allergy against each medication
        for allergy in allergies:
            allergy_lower = allergy.lower().strip()
            
            for pattern in cross_sensitivity_patterns:
                if allergy_lower in pattern["allergy_triggers"]:
                    # Check if any medications match the cross-reactive drugs
                    for medication in all_medications:
                        med_lower = medication.lower().strip()
                        if med_lower in pattern["cross_reactive_drugs"]:
                            cross_sensitivity_analysis["potential_cross_reactions"].append({
                                "allergy": allergy,
                                "medication": medication,
                                "pattern": pattern["pattern_name"],
                                "risk_level": pattern["risk_level"],
                                "description": pattern["description"]
                            })
                            
        # Generate monitoring recommendations based on findings
        if cross_sensitivity_analysis["potential_cross_reactions"]:
            for reaction in cross_sensitivity_analysis["potential_cross_reactions"]:
                if reaction["risk_level"] == "HIGH":
                    cross_sensitivity_analysis["monitoring_recommendations"].append({
                        "medication": reaction["medication"],
                        "recommendation": f"Avoid due to high cross-sensitivity risk with {reaction['allergy']}",
                        "urgency": "IMMEDIATE"
                    })
                elif reaction["risk_level"] == "MODERATE":
                    cross_sensitivity_analysis["monitoring_recommendations"].append({
                        "medication": reaction["medication"],
                        "recommendation": f"Use with extreme caution; monitor for allergic reactions",
                        "urgency": "HIGH"
                    })
                    
        return cross_sensitivity_analysis
        
    def generate_safety_recommendations(self, original_safety: Dict, alternatives_safety: Dict,
                                      contraindications: Dict, cross_sensitivity: Dict) -> List[Dict[str, Any]]:
        """
        Generate comprehensive safety recommendations
        """
        recommendations = []
        
        # Recommendations for unsafe original medications
        for unsafe_med in original_safety.get("unsafe_medications", []):
            recommendations.append({
                "type": "URGENT_DISCONTINUATION",
                "medication": unsafe_med["medication"],
                "action": "Discontinue immediately",
                "reason": f"Allergy conflict: {', '.join(unsafe_med.get('conflicting_allergies', []))}",
                "priority": "CRITICAL"
            })
            
        # Recommendations for medications requiring caution
        for caution_med in original_safety.get("caution_medications", []):
            recommendations.append({
                "type": "ENHANCED_MONITORING",
                "medication": caution_med["medication"],
                "action": "Continue with enhanced monitoring",
                "reason": caution_med.get("caution_reason", "General caution advised"),
                "priority": "HIGH"
            })
            
        # Recommendations for cross-sensitivity risks
        for cross_reaction in cross_sensitivity.get("potential_cross_reactions", []):
            if cross_reaction["risk_level"] == "HIGH":
                recommendations.append({
                    "type": "CROSS_SENSITIVITY_ALERT",
                    "medication": cross_reaction["medication"],
                    "action": "Avoid or use alternative",
                    "reason": f"High cross-sensitivity risk with {cross_reaction['allergy']}",
                    "priority": "CRITICAL"
                })
                
        # Recommendations for contraindications
        for med, contraind_data in contraindications.get("original_medications", {}).items():
            if contraind_data.get("severity") == "high":
                recommendations.append({
                    "type": "CONTRAINDICATION_WARNING",
                    "medication": med,
                    "action": "Review contraindications",
                    "reason": f"Contraindications present: {', '.join(contraind_data.get('contraindications', []))}",
                    "priority": "HIGH"
                })
                
        return recommendations
        
    def calculate_safety_score(self, original_safety: Dict, alternatives_safety: Dict) -> float:
        """
        Calculate overall safety score (0-100)
        """
        score = 100.0
        
        # Deduct points for unsafe medications
        unsafe_count = len(original_safety.get("unsafe_medications", []))
        score -= unsafe_count * 25.0
        
        # Deduct points for caution medications
        caution_count = len(original_safety.get("caution_medications", []))
        score -= caution_count * 10.0
        
        # Add points for safe alternatives
        total_alternatives = 0
        safe_alternatives = 0
        
        for alternatives in alternatives_safety.values():
            for alt in alternatives:
                total_alternatives += 1
                if alt.get("allergy_safe", False):
                    safe_alternatives += 1
                    
        if total_alternatives > 0:
            alternative_safety_ratio = safe_alternatives / total_alternatives
            score += alternative_safety_ratio * 10.0
            
        return max(0.0, min(100.0, score))
        
    def calculate_alternative_safety_score(self, allergy_check: Dict) -> float:
        """
        Calculate safety score for an individual alternative
        """
        base_score = 1.0
        
        if not allergy_check.get("is_safe", True):
            base_score = 0.0
        elif allergy_check.get("requires_caution", False):
            base_score = 0.6
            
        return base_score
        
    def generate_critical_alerts(self, original_safety: Dict, alternatives_safety: Dict, 
                               contraindications: Dict) -> List[str]:
        """
        Generate critical safety alerts
        """
        alerts = []
        
        # Critical allergy conflicts
        unsafe_meds = original_safety.get("unsafe_medications", [])
        if unsafe_meds:
            alerts.append(f"CRITICAL: {len(unsafe_meds)} medication(s) have direct allergy conflicts")
            
        # High-severity contraindications
        for med, contraind_data in contraindications.get("original_medications", {}).items():
            if contraind_data.get("severity") == "high":
                alerts.append(f"WARNING: {med} has high-severity contraindications")
                
        return alerts
        
    def assess_contraindication_severity(self, contraindications: List[str]) -> str:
        """
        Assess the severity of contraindications
        """
        if not contraindications:
            return "none"
            
        high_severity_keywords = ["contraindicated", "avoid", "dangerous", "severe", "life-threatening"]
        
        for contraindication in contraindications:
            contraind_lower = contraindication.lower()
            if any(keyword in contraind_lower for keyword in high_severity_keywords):
                return "high"
                
        return "moderate"
        
    def get_cross_sensitivity_patterns(self) -> List[Dict[str, Any]]:
        """
        Get known cross-sensitivity patterns
        """
        return [
            {
                "pattern_name": "Penicillin Cross-Sensitivity",
                "allergy_triggers": ["penicillin", "amoxicillin", "ampicillin"],
                "cross_reactive_drugs": ["cephalexin", "cefazolin", "aztreonam"],
                "risk_level": "MODERATE",
                "description": "Beta-lactam cross-sensitivity pattern"
            },
            {
                "pattern_name": "Sulfa Drug Cross-Sensitivity",
                "allergy_triggers": ["sulfa", "sulfamethoxazole", "trimethoprim"],
                "cross_reactive_drugs": ["furosemide", "hydrochlorothiazide", "celecoxib"],
                "risk_level": "MODERATE",
                "description": "Sulfonamide cross-sensitivity pattern"
            },
            {
                "pattern_name": "NSAID Cross-Sensitivity",
                "allergy_triggers": ["aspirin", "ibuprofen", "naproxen"],
                "cross_reactive_drugs": ["celecoxib", "diclofenac", "meloxicam"],
                "risk_level": "HIGH",
                "description": "Non-steroidal anti-inflammatory drug cross-sensitivity"
            }
        ]
