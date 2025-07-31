"""
Allergy Filter Tool - Checks medications against patient allergies and cross-sensitivities
"""

import logging
from typing import Dict, List, Any
from crewai.tools import BaseTool

logger = logging.getLogger(__name__)

class AllergyFilterTool(BaseTool):
    """
    Tool for checking medication safety against patient allergies and cross-sensitivities
    """
    
    name: str = "AllergyFilterTool"
    description: str = "Check medication safety against patient allergies, identify cross-sensitivities, and provide allergy-based filtering"
    
    def __init__(self):
        super().__init__()
        
    def _run(self, medication: str, allergies: List[str]) -> Dict[str, Any]:
        """
        Check medication against patient allergies
        
        Args:
            medication: Medication name to check
            allergies: List of patient allergies
            
        Returns:
            Allergy safety assessment
        """
        return self.check_medication_allergies(medication, allergies)
        
    def check_medication_allergies(self, medication: str, allergies: List[str]) -> Dict[str, Any]:
        """
        Comprehensive allergy check for a medication
        
        Args:
            medication: Medication name
            allergies: List of patient allergies
            
        Returns:
            Detailed allergy safety assessment
        """
        try:
            logger.info(f"Checking {medication} against {len(allergies)} known allergies")
            
            # Normalize inputs
            med_normalized = medication.lower().strip()
            allergies_normalized = [allergy.lower().strip() for allergy in allergies]
            
            # Initialize safety assessment
            safety_assessment = {
                "medication": medication,
                "patient_allergies": allergies,
                "is_safe": True,
                "conflicting_allergies": [],
                "requires_caution": False,
                "caution_reason": "",
                "cross_sensitivities": [],
                "severity": "none",
                "recommendations": [],
                "confidence": "high"
            }
            
            # Check direct allergy matches
            direct_conflicts = self._check_direct_allergies(med_normalized, allergies_normalized)
            if direct_conflicts:
                safety_assessment["is_safe"] = False
                safety_assessment["conflicting_allergies"] = direct_conflicts
                safety_assessment["severity"] = "severe"
                safety_assessment["recommendations"].append("Avoid this medication completely")
                
            # Check cross-sensitivities if no direct conflicts
            if safety_assessment["is_safe"]:
                cross_sensitivities = self._check_cross_sensitivities(med_normalized, allergies_normalized)
                if cross_sensitivities:
                    high_risk_cross = [cs for cs in cross_sensitivities if cs.get("risk_level") == "HIGH"]
                    moderate_risk_cross = [cs for cs in cross_sensitivities if cs.get("risk_level") == "MODERATE"]
                    
                    if high_risk_cross:
                        safety_assessment["is_safe"] = False
                        safety_assessment["severity"] = "high"
                        safety_assessment["cross_sensitivities"] = high_risk_cross
                        safety_assessment["recommendations"].append("High cross-sensitivity risk - avoid medication")
                    elif moderate_risk_cross:
                        safety_assessment["requires_caution"] = True
                        safety_assessment["caution_reason"] = "Potential cross-sensitivity"
                        safety_assessment["cross_sensitivities"] = moderate_risk_cross
                        safety_assessment["severity"] = "moderate"
                        safety_assessment["recommendations"].append("Use with extreme caution and monitoring")
                        
            # Check ingredient-based allergies
            if safety_assessment["is_safe"] and not safety_assessment["requires_caution"]:
                ingredient_check = self._check_ingredient_allergies(med_normalized, allergies_normalized)
                if ingredient_check["has_conflict"]:
                    safety_assessment["is_safe"] = False
                    safety_assessment["conflicting_allergies"] = ingredient_check["conflicting_ingredients"]
                    safety_assessment["severity"] = "moderate"
                    safety_assessment["recommendations"].append("Contains allergenic ingredients")
                    
            # Generate final recommendations
            final_recommendations = self._generate_allergy_recommendations(safety_assessment)
            safety_assessment["recommendations"].extend(final_recommendations)
            
            # Set monitoring requirements
            safety_assessment["monitoring"] = self._determine_monitoring_requirements(safety_assessment)
            
            logger.info(f"Allergy check completed: {medication} is {'safe' if safety_assessment['is_safe'] else 'unsafe'}")
            return safety_assessment
            
        except Exception as e:
            logger.error(f"Error in allergy check for {medication}: {str(e)}")
            return {
                "medication": medication,
                "patient_allergies": allergies,
                "is_safe": False,
                "error": str(e),
                "confidence": "low",
                "recommendations": ["Unable to verify allergy safety - consult healthcare provider"]
            }
            
    def filter_safe_medications(self, medications: List[str], allergies: List[str]) -> Dict[str, Any]:
        """
        Filter a list of medications for allergy safety
        
        Args:
            medications: List of medications to check
            allergies: List of patient allergies
            
        Returns:
            Categorized medication safety results
        """
        try:
            results = {
                "safe_medications": [],
                "unsafe_medications": [],
                "caution_medications": [],
                "unknown_medications": [],
                "total_checked": len(medications),
                "safety_summary": {}
            }
            
            for medication in medications:
                allergy_check = self.check_medication_allergies(medication, allergies)
                
                if allergy_check.get("error"):
                    results["unknown_medications"].append({
                        "medication": medication,
                        "reason": allergy_check["error"]
                    })
                elif allergy_check["is_safe"] and not allergy_check["requires_caution"]:
                    results["safe_medications"].append(medication)
                elif allergy_check["requires_caution"]:
                    results["caution_medications"].append({
                        "medication": medication,
                        "caution_reason": allergy_check["caution_reason"],
                        "cross_sensitivities": allergy_check.get("cross_sensitivities", [])
                    })
                else:
                    results["unsafe_medications"].append({
                        "medication": medication,
                        "conflicting_allergies": allergy_check["conflicting_allergies"],
                        "severity": allergy_check["severity"]
                    })
                    
            # Generate safety summary
            results["safety_summary"] = {
                "safe_count": len(results["safe_medications"]),
                "unsafe_count": len(results["unsafe_medications"]),
                "caution_count": len(results["caution_medications"]),
                "unknown_count": len(results["unknown_medications"]),
                "overall_safety": self._calculate_overall_safety_score(results)
            }
            
            return results
            
        except Exception as e:
            logger.error(f"Error filtering medications for allergies: {str(e)}")
            return {
                "error": str(e),
                "total_checked": len(medications),
                "safety_summary": {"overall_safety": 0.0}
            }
            
    def get_alternative_medications(self, unsafe_medication: str, allergies: List[str]) -> List[Dict[str, Any]]:
        """
        Get allergy-safe alternatives for an unsafe medication
        
        Args:
            unsafe_medication: Medication that has allergy conflicts
            allergies: List of patient allergies
            
        Returns:
            List of safe alternative medications
        """
        try:
            alternatives = []
            
            # Get medication category for finding alternatives
            med_info = self.allergy_database.get(unsafe_medication.lower().strip(), {})
            medication_category = med_info.get("category", "unknown")
            
            # Find alternatives in the same category
            category_medications = self._get_medications_by_category(medication_category)
            
            for alt_med in category_medications:
                if alt_med.lower() != unsafe_medication.lower():
                    allergy_check = self.check_medication_allergies(alt_med, allergies)
                    
                    if allergy_check["is_safe"]:
                        alternatives.append({
                            "medication": alt_med,
                            "safety_status": "safe",
                            "requires_caution": allergy_check["requires_caution"],
                            "caution_reason": allergy_check.get("caution_reason", ""),
                            "confidence": allergy_check.get("confidence", "medium")
                        })
                        
            # Sort by safety and confidence
            alternatives.sort(key=lambda x: (
                not x["requires_caution"],  # Safe medications first
                x["confidence"] == "high"   # High confidence first
            ), reverse=True)
            
            return alternatives[:5]  # Return top 5 alternatives
            
        except Exception as e:
            logger.error(f"Error finding alternatives for {unsafe_medication}: {str(e)}")
            return []
            
    def _check_direct_allergies(self, medication: str, allergies: List[str]) -> List[str]:
        """
        Check for direct allergy matches
        """
        direct_conflicts = []
        
        # Get medication info
        med_info = self.allergy_database.get(medication, {})
        med_names = [medication] + med_info.get("alternative_names", [])
        med_ingredients = med_info.get("active_ingredients", [])
        
        for allergy in allergies:
            # Check medication names
            if any(allergy in name.lower() or name.lower() in allergy for name in med_names):
                direct_conflicts.append(allergy)
                continue
                
            # Check active ingredients
            if any(allergy in ingredient.lower() or ingredient.lower() in allergy 
                  for ingredient in med_ingredients):
                direct_conflicts.append(allergy)
                continue
                
        return direct_conflicts
        
    def _check_cross_sensitivities(self, medication: str, allergies: List[str]) -> List[Dict[str, Any]]:
        """
        Check for cross-sensitivity patterns
        """
        cross_sensitivities = []
        
        for pattern in self.cross_sensitivity_patterns:
            # Check if medication matches the pattern
            pattern_medications = pattern.get("medications", [])
            if not any(med.lower() in medication or medication in med.lower() 
                      for med in pattern_medications):
                continue
                
            # Check if patient has relevant allergies
            trigger_allergies = pattern.get("trigger_allergies", [])
            for allergy in allergies:
                if any(trigger.lower() in allergy or allergy in trigger.lower() 
                      for trigger in trigger_allergies):
                    cross_sensitivities.append({
                        "pattern_name": pattern.get("pattern_name", "Unknown"),
                        "trigger_allergy": allergy,
                        "risk_level": pattern.get("risk_level", "MODERATE"),
                        "mechanism": pattern.get("mechanism", "Unknown"),
                        "description": pattern.get("description", "Cross-sensitivity detected")
                    })
                    
        return cross_sensitivities
        
    def _check_ingredient_allergies(self, medication: str, allergies: List[str]) -> Dict[str, Any]:
        """
        Check for allergies to medication ingredients
        """
        med_info = self.allergy_database.get(medication, {})
        ingredients = med_info.get("active_ingredients", []) + med_info.get("inactive_ingredients", [])
        
        conflicting_ingredients = []
        
        for ingredient in ingredients:
            for allergy in allergies:
                if (ingredient.lower() in allergy or allergy in ingredient.lower() or 
                    self._check_ingredient_similarity(ingredient, allergy)):
                    conflicting_ingredients.append(ingredient)
                    
        return {
            "has_conflict": len(conflicting_ingredients) > 0,
            "conflicting_ingredients": conflicting_ingredients
        }
        
    def _check_ingredient_similarity(self, ingredient: str, allergy: str) -> bool:
        """
        Check for similar ingredient names that might indicate allergy
        """
        # Simple similarity check for common ingredient variations
        similarity_patterns = [
            ("penicillin", ["penicillin", "amoxicillin", "ampicillin"]),
            ("sulfa", ["sulfamethoxazole", "sulfadiazine", "sulfasalazine"]),
            ("aspirin", ["salicylate", "acetylsalicylic"]),
            ("latex", ["latex", "rubber"])
        ]
        
        ingredient_lower = ingredient.lower()
        allergy_lower = allergy.lower()
        
        for pattern_name, pattern_ingredients in similarity_patterns:
            if any(pattern_ing in ingredient_lower for pattern_ing in pattern_ingredients):
                if pattern_name in allergy_lower:
                    return True
                    
        return False
        
    def _generate_allergy_recommendations(self, safety_assessment: Dict) -> List[str]:
        """
        Generate specific recommendations based on allergy assessment
        """
        recommendations = []
        
        if not safety_assessment["is_safe"]:
            severity = safety_assessment.get("severity", "moderate")
            if severity == "severe":
                recommendations.append("URGENT: Do not administer - severe allergy risk")
                recommendations.append("Notify all healthcare providers of this contraindication")
            elif severity == "high":
                recommendations.append("Avoid medication due to high cross-sensitivity risk")
                recommendations.append("Consider alternative medications in different drug class")
            else:
                recommendations.append("Use alternative medication to avoid allergy risk")
                
        elif safety_assessment["requires_caution"]:
            recommendations.append("If medication is essential:")
            recommendations.append("- Administer in monitored setting")
            recommendations.append("- Have emergency allergy treatment available")
            recommendations.append("- Start with lowest effective dose")
            recommendations.append("- Monitor closely for allergic reactions")
            
        return recommendations
        
    def _determine_monitoring_requirements(self, safety_assessment: Dict) -> List[str]:
        """
        Determine monitoring requirements based on allergy risk
        """
        monitoring = []
        
        if not safety_assessment["is_safe"]:
            monitoring.append("Contraindicated - no monitoring applicable")
        elif safety_assessment["requires_caution"]:
            monitoring.extend([
                "Monitor for allergic reactions (rash, itching, difficulty breathing)",
                "Check vital signs frequently after administration",
                "Have epinephrine and antihistamines readily available",
                "Document any adverse reactions immediately"
            ])
        else:
            monitoring.append("Standard monitoring for therapeutic effects")
            
        return monitoring
        
    def _calculate_overall_safety_score(self, results: Dict) -> float:
        """
        Calculate overall safety score for a medication list
        """
        total = results["total_checked"]
        if total == 0:
            return 0.0
            
        safe = results["safety_summary"]["safe_count"]
        caution = results["safety_summary"]["caution_count"]
        
        # Safe medications get full points, caution medications get partial points
        score = (safe + caution * 0.5) / total * 100
        
        return round(score, 1)
        
    def _get_medications_by_category(self, category: str) -> List[str]:
        """
        Get medications in a specific therapeutic category
        """
        medications = []
        
        for med_name, med_info in self.allergy_database.items():
            if med_info.get("category", "").lower() == category.lower():
                medications.append(med_name)
                
        return medications
        
    def _initialize_allergy_database(self) -> Dict[str, Dict[str, Any]]:
        """
        Initialize comprehensive allergy database
        """
        return {
            # Penicillins and Beta-lactams
            "penicillin": {
                "category": "antibiotic",
                "drug_class": "beta_lactam",
                "alternative_names": ["penicillin_g", "penicillin_v"],
                "active_ingredients": ["penicillin"],
                "cross_reactive_drugs": ["amoxicillin", "ampicillin", "cephalexin"],
                "allergy_prevalence": "high"
            },
            "amoxicillin": {
                "category": "antibiotic", 
                "drug_class": "beta_lactam",
                "alternative_names": ["amoxil", "trimox"],
                "active_ingredients": ["amoxicillin"],
                "cross_reactive_drugs": ["penicillin", "ampicillin"],
                "allergy_prevalence": "high"
            },
            "ampicillin": {
                "category": "antibiotic",
                "drug_class": "beta_lactam", 
                "alternative_names": ["principen", "omnipen"],
                "active_ingredients": ["ampicillin"],
                "cross_reactive_drugs": ["penicillin", "amoxicillin"],
                "allergy_prevalence": "high"
            },
            "cephalexin": {
                "category": "antibiotic",
                "drug_class": "cephalosporin",
                "alternative_names": ["keflex", "cephalexin"],
                "active_ingredients": ["cephalexin"],
                "cross_reactive_drugs": ["penicillin"],  # Low cross-reactivity
                "allergy_prevalence": "moderate"
            },
            
            # Sulfonamides
            "sulfamethoxazole": {
                "category": "antibiotic",
                "drug_class": "sulfonamide",
                "alternative_names": ["bactrim", "septra"],
                "active_ingredients": ["sulfamethoxazole", "trimethoprim"],
                "cross_reactive_drugs": ["furosemide", "hydrochlorothiazide"],
                "allergy_prevalence": "moderate"
            },
            
            # NSAIDs
            "aspirin": {
                "category": "nsaid",
                "drug_class": "salicylate",
                "alternative_names": ["acetylsalicylic_acid", "asa"],
                "active_ingredients": ["acetylsalicylic_acid"],
                "cross_reactive_drugs": ["ibuprofen", "naproxen", "celecoxib"],
                "allergy_prevalence": "moderate"
            },
            "ibuprofen": {
                "category": "nsaid",
                "drug_class": "propionic_acid",
                "alternative_names": ["advil", "motrin"],
                "active_ingredients": ["ibuprofen"],
                "cross_reactive_drugs": ["aspirin", "naproxen"],
                "allergy_prevalence": "moderate"
            },
            "naproxen": {
                "category": "nsaid",
                "drug_class": "propionic_acid",
                "alternative_names": ["aleve", "naprosyn"],
                "active_ingredients": ["naproxen"],
                "cross_reactive_drugs": ["aspirin", "ibuprofen"],
                "allergy_prevalence": "moderate"
            },
            "celecoxib": {
                "category": "nsaid",
                "drug_class": "cox2_inhibitor",
                "alternative_names": ["celebrex"],
                "active_ingredients": ["celecoxib"],
                "cross_reactive_drugs": ["aspirin"],  # Contains sulfonamide moiety
                "allergy_prevalence": "low"
            },
            
            # Statins
            "atorvastatin": {
                "category": "statin",
                "drug_class": "hmg_coa_reductase_inhibitor",
                "alternative_names": ["lipitor"],
                "active_ingredients": ["atorvastatin_calcium"],
                "cross_reactive_drugs": [],
                "allergy_prevalence": "low"
            },
            "simvastatin": {
                "category": "statin",
                "drug_class": "hmg_coa_reductase_inhibitor",
                "alternative_names": ["zocor"],
                "active_ingredients": ["simvastatin"],
                "cross_reactive_drugs": [],
                "allergy_prevalence": "low"
            },
            
            # Diuretics
            "furosemide": {
                "category": "diuretic",
                "drug_class": "loop_diuretic",
                "alternative_names": ["lasix"],
                "active_ingredients": ["furosemide"],
                "cross_reactive_drugs": ["sulfamethoxazole"],  # Sulfonamide structure
                "allergy_prevalence": "low"
            },
            "hydrochlorothiazide": {
                "category": "diuretic",
                "drug_class": "thiazide_diuretic",
                "alternative_names": ["hctz", "microzide"],
                "active_ingredients": ["hydrochlorothiazide"],
                "cross_reactive_drugs": ["sulfamethoxazole"],  # Sulfonamide structure
                "allergy_prevalence": "low"
            },
            
            # ACE Inhibitors
            "lisinopril": {
                "category": "ace_inhibitor",
                "drug_class": "ace_inhibitor",
                "alternative_names": ["prinivil", "zestril"],
                "active_ingredients": ["lisinopril"],
                "cross_reactive_drugs": ["enalapril", "captopril"],
                "allergy_prevalence": "low"
            },
            
            # Anticoagulants
            "warfarin": {
                "category": "anticoagulant",
                "drug_class": "vitamin_k_antagonist",
                "alternative_names": ["coumadin", "jantoven"],
                "active_ingredients": ["warfarin_sodium"],
                "cross_reactive_drugs": [],
                "allergy_prevalence": "very_low"
            },
            
            # Diabetes medications
            "metformin": {
                "category": "diabetes",
                "drug_class": "biguanide",
                "alternative_names": ["glucophage", "fortamet"],
                "active_ingredients": ["metformin_hydrochloride"],
                "cross_reactive_drugs": [],
                "allergy_prevalence": "very_low"
            }
        }
        
    def _initialize_cross_sensitivity_patterns(self) -> List[Dict[str, Any]]:
        """
        Initialize cross-sensitivity patterns database
        """
        return [
            {
                "pattern_name": "Beta-lactam Cross-Sensitivity",
                "trigger_allergies": ["penicillin", "amoxicillin", "ampicillin"],
                "medications": ["cephalexin", "cefazolin", "aztreonam"],
                "risk_level": "MODERATE",
                "mechanism": "beta_lactam_structure_similarity",
                "description": "Cross-reactivity between penicillins and cephalosporins",
                "prevalence": "5-10%"
            },
            {
                "pattern_name": "Penicillin-Carbapenem Cross-Sensitivity", 
                "trigger_allergies": ["penicillin", "amoxicillin"],
                "medications": ["meropenem", "imipenem"],
                "risk_level": "HIGH",
                "mechanism": "beta_lactam_ring_structure",
                "description": "High cross-reactivity between penicillins and carbapenems",
                "prevalence": "30-50%"
            },
            {
                "pattern_name": "Sulfonamide Cross-Sensitivity",
                "trigger_allergies": ["sulfa", "sulfamethoxazole", "trimethoprim"],
                "medications": ["furosemide", "hydrochlorothiazide", "celecoxib"],
                "risk_level": "MODERATE", 
                "mechanism": "sulfonamide_moiety",
                "description": "Cross-reactivity between sulfa antibiotics and sulfonamide-containing drugs",
                "prevalence": "10-15%"
            },
            {
                "pattern_name": "NSAID Cross-Sensitivity",
                "trigger_allergies": ["aspirin", "ibuprofen", "naproxen"],
                "medications": ["celecoxib", "diclofenac", "meloxicam"],
                "risk_level": "HIGH",
                "mechanism": "cox_inhibition_hypersensitivity", 
                "description": "Cross-reactivity among NSAIDs due to COX inhibition",
                "prevalence": "20-40%"
            },
            {
                "pattern_name": "ACE Inhibitor Cross-Sensitivity",
                "trigger_allergies": ["lisinopril", "enalapril"],
                "medications": ["captopril", "ramipril", "benazepril"],
                "risk_level": "MODERATE",
                "mechanism": "ace_inhibitor_class_effect",
                "description": "Cross-reactivity among ACE inhibitors",
                "prevalence": "10-20%"
            },
            {
                "pattern_name": "Local Anesthetic Cross-Sensitivity",
                "trigger_allergies": ["lidocaine", "procaine"],
                "medications": ["benzocaine", "novocaine"],
                "risk_level": "MODERATE",
                "mechanism": "ester_amide_structure",
                "description": "Cross-reactivity among local anesthetics",
                "prevalence": "5-15%"
            }
        ]
