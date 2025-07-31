"""
Formulary Lookup Tool - Checks insurance formulary coverage and prior authorization requirements
"""

import logging
from typing import Dict, List, Any, Optional
from crewai.tools import BaseTool
import os

logger = logging.getLogger(__name__)

class FormularyLookupTool(BaseTool):
    """
    Tool for checking insurance formulary coverage, tiers, and prior authorization requirements
    """
    
    name: str = "FormularyLookupTool"
    description: str = "Check insurance formulary coverage, tier placement, prior authorization requirements, and coverage restrictions"
    
    def __init__(self):
        super().__init__()
        
    def _run(self, medication: str) -> Dict[str, Any]:
        """
        Check formulary coverage for a medication
        
        Args:
            medication: Medication name to check
            
        Returns:
            Formulary coverage information
        """
        return self.check_formulary_coverage(medication)
        
    def check_formulary_coverage(self, medication: str) -> Dict[str, Any]:
        """
        Check comprehensive formulary coverage for a medication
        
        Args:
            medication: Medication name
            
        Returns:
            Detailed formulary coverage information
        """
        try:
            logger.info(f"Checking formulary coverage for {medication}")
            
            # Normalize medication name
            med_normalized = medication.lower().strip()
            
            # Check formulary database
            formulary_info = self._get_formulary_info(med_normalized)
            
            # Check prior authorization requirements
            prior_auth_info = self._get_prior_auth_info(med_normalized)
            
            # Check step therapy requirements
            step_therapy_info = self._get_step_therapy_info(med_normalized)
            
            # Check quantity limits and restrictions
            restrictions_info = self._get_coverage_restrictions(med_normalized)
            
            # Get preferred alternatives if not covered or high tier
            alternatives_info = self._get_preferred_alternatives(med_normalized, formulary_info)
            
            # Compile comprehensive coverage information
            coverage_info = {
                "medication": medication,
                "is_covered": formulary_info["is_covered"],
                "tier": formulary_info["tier"],
                "tier_description": formulary_info["tier_description"],
                "copay": formulary_info["copay"],
                "prior_auth_required": prior_auth_info["required"],
                "prior_auth_criteria": prior_auth_info.get("criteria", []),
                "step_therapy": step_therapy_info["required"],
                "step_therapy_requirements": step_therapy_info.get("requirements", []),
                "quantity_limits": restrictions_info.get("quantity_limits"),
                "restrictions": restrictions_info.get("restrictions", []),
                "preferred_alternatives": alternatives_info,
                "coverage_status": self._determine_coverage_status(formulary_info, prior_auth_info, step_therapy_info),
                "patient_cost_estimate": self._estimate_patient_cost(formulary_info, prior_auth_info),
                "coverage_confidence": formulary_info.get("confidence", "medium"),
                "last_updated": self._get_timestamp()
            }
            
            logger.info(f"Formulary check completed: {medication} - {coverage_info['coverage_status']}")
            return coverage_info
            
        except Exception as e:
            logger.error(f"Error checking formulary coverage for {medication}: {str(e)}")
            return self._get_error_coverage_template(medication, str(e))
            
    def check_prior_authorization_requirements(self, medication: str) -> Dict[str, Any]:
        """
        Check detailed prior authorization requirements
        
        Args:
            medication: Medication name
            
        Returns:
            Detailed prior authorization information
        """
        try:
            med_normalized = medication.lower().strip()
            
            # Get prior auth info
            prior_auth_info = self._get_prior_auth_info(med_normalized)
            
            if not prior_auth_info["required"]:
                return {
                    "medication": medication,
                    "required": False,
                    "status": "no_prior_auth_required"
                }
                
            # Get detailed requirements
            detailed_requirements = self._get_detailed_prior_auth_requirements(med_normalized)
            
            return {
                "medication": medication,
                "required": True,
                "criteria": prior_auth_info["criteria"],
                "documentation_required": detailed_requirements["documentation"],
                "clinical_criteria": detailed_requirements["clinical_criteria"],
                "timeline": detailed_requirements["timeline"],
                "approval_likelihood": detailed_requirements["approval_likelihood"],
                "alternative_if_denied": detailed_requirements["alternatives"],
                "appeal_process": detailed_requirements["appeal_info"]
            }
            
        except Exception as e:
            logger.error(f"Error checking prior auth for {medication}: {str(e)}")
            return {"medication": medication, "required": True, "error": str(e)}
            
    def check_formulary_tier_placement(self, medications: List[str]) -> Dict[str, Any]:
        """
        Check tier placement for multiple medications
        
        Args:
            medications: List of medications to check
            
        Returns:
            Tier analysis for all medications
        """
        try:
            tier_analysis = {
                "medications_checked": len(medications),
                "tier_distribution": {"tier_1": 0, "tier_2": 0, "tier_3": 0, "tier_4": 0, "tier_5": 0, "not_covered": 0},
                "individual_tiers": {},
                "coverage_summary": {},
                "optimization_opportunities": []
            }
            
            for medication in medications:
                coverage_info = self.check_formulary_coverage(medication)
                tier = coverage_info["tier"]
                
                # Update tier distribution
                tier_key = tier.lower().replace(" ", "_")
                if tier_key in tier_analysis["tier_distribution"]:
                    tier_analysis["tier_distribution"][tier_key] += 1
                else:
                    tier_analysis["tier_distribution"]["not_covered"] += 1
                    
                # Store individual tier info
                tier_analysis["individual_tiers"][medication] = {
                    "tier": tier,
                    "copay": coverage_info["copay"],
                    "covered": coverage_info["is_covered"],
                    "prior_auth": coverage_info["prior_auth_required"]
                }
                
                # Identify optimization opportunities
                if not coverage_info["is_covered"] or tier in ["Tier 4", "Tier 5"]:
                    alternatives = coverage_info.get("preferred_alternatives", [])
                    if alternatives:
                        tier_analysis["optimization_opportunities"].append({
                            "medication": medication,
                            "current_tier": tier,
                            "issue": "High tier or not covered",
                            "alternatives": alternatives[:3]  # Top 3 alternatives
                        })
                        
            # Generate coverage summary
            total_meds = len(medications)
            covered_meds = sum(1 for info in tier_analysis["individual_tiers"].values() if info["covered"])
            
            tier_analysis["coverage_summary"] = {
                "total_medications": total_meds,
                "covered_medications": covered_meds,
                "coverage_percentage": (covered_meds / total_meds * 100) if total_meds > 0 else 0,
                "preferred_tier_count": tier_analysis["tier_distribution"]["tier_1"] + tier_analysis["tier_distribution"]["tier_2"],
                "optimization_opportunities_count": len(tier_analysis["optimization_opportunities"])
            }
            
            return tier_analysis
            
        except Exception as e:
            logger.error(f"Error checking formulary tiers: {str(e)}")
            return {"error": str(e), "medications_checked": len(medications)}
            
    def get_formulary_alternatives(self, medication: str, therapeutic_class: str = None) -> List[Dict[str, Any]]:
        """
        Get formulary-preferred alternatives for a medication
        
        Args:
            medication: Original medication
            therapeutic_class: Therapeutic class for finding alternatives
            
        Returns:
            List of formulary-preferred alternatives
        """
        try:
            med_normalized = medication.lower().strip()
            
            # Get current medication's formulary status
            current_coverage = self.check_formulary_coverage(medication)
            
            # Find alternatives in formulary database
            alternatives = []
            
            # Get therapeutic class if not provided
            if not therapeutic_class:
                med_info = self.formulary_database.get(med_normalized, {})
                therapeutic_class = med_info.get("therapeutic_class", "unknown")
                
            # Find alternatives in the same therapeutic class
            for alt_med, alt_info in self.formulary_database.items():
                if (alt_info.get("therapeutic_class") == therapeutic_class and 
                    alt_med != med_normalized and alt_info.get("is_covered", False)):
                    
                    alt_coverage = self.check_formulary_coverage(alt_med)
                    
                    alternatives.append({
                        "medication": alt_med,
                        "tier": alt_coverage["tier"],
                        "copay": alt_coverage["copay"],
                        "prior_auth_required": alt_coverage["prior_auth_required"],
                        "tier_advantage": self._calculate_tier_advantage(current_coverage["tier"], alt_coverage["tier"]),
                        "cost_advantage": self._calculate_cost_advantage(current_coverage, alt_coverage),
                        "formulary_preference": alt_info.get("formulary_preference", "standard")
                    })
                    
            # Sort alternatives by tier advantage and cost
            alternatives.sort(key=lambda x: (x["tier_advantage"], -x["cost_advantage"]), reverse=True)
            
            return alternatives[:5]  # Return top 5 alternatives
            
        except Exception as e:
            logger.error(f"Error finding formulary alternatives for {medication}: {str(e)}")
            return []
            
    def _get_formulary_info(self, medication: str) -> Dict[str, Any]:
        """
        Get formulary information for a medication
        """
        # Direct lookup
        if medication in self.formulary_database:
            formulary_data = self.formulary_database[medication].copy()
            formulary_data["confidence"] = "high"
            return formulary_data
            
        # Partial match lookup
        for med_name, formulary_data in self.formulary_database.items():
            if medication in med_name or med_name in medication:
                formulary_data = formulary_data.copy()
                formulary_data["confidence"] = "medium"
                return formulary_data
                
        # Check alternative names
        for med_name, formulary_data in self.formulary_database.items():
            alternative_names = formulary_data.get("alternative_names", [])
            if any(alt_name.lower() in medication or medication in alt_name.lower() 
                  for alt_name in alternative_names):
                formulary_data = formulary_data.copy()
                formulary_data["confidence"] = "medium"
                return formulary_data
                
        # Return not covered template
        return self._get_not_covered_template(medication)
        
    def _get_prior_auth_info(self, medication: str) -> Dict[str, Any]:
        """
        Get prior authorization information
        """
        if medication in self.prior_auth_database:
            return self.prior_auth_database[medication]
            
        # Check for partial matches
        for med_name, pa_info in self.prior_auth_database.items():
            if medication in med_name or med_name in medication:
                return pa_info
                
        # Default to no prior auth required
        return {"required": False, "criteria": []}
        
    def _get_step_therapy_info(self, medication: str) -> Dict[str, Any]:
        """
        Get step therapy information
        """
        for protocol in self.step_therapy_protocols:
            if medication in protocol.get("medications", []):
                return {
                    "required": True,
                    "protocol_name": protocol["protocol_name"],
                    "requirements": protocol["requirements"],
                    "first_line_options": protocol["first_line_medications"]
                }
                
        return {"required": False}
        
    def _get_coverage_restrictions(self, medication: str) -> Dict[str, Any]:
        """
        Get coverage restrictions and quantity limits
        """
        restrictions = {
            "quantity_limits": None,
            "restrictions": [],
            "special_requirements": []
        }
        
        # Define quantity limits for specific medications
        quantity_limits_map = {
            "atorvastatin": {"quantity": 30, "days": 30, "refills": 5},
            "simvastatin": {"quantity": 30, "days": 30, "refills": 5},
            "metformin": {"quantity": 60, "days": 30, "refills": 5},
            "lisinopril": {"quantity": 30, "days": 30, "refills": 5},
            "warfarin": {"quantity": 30, "days": 30, "refills": 2},  # More restricted
            "digoxin": {"quantity": 30, "days": 30, "refills": 3}
        }
        
        if medication in quantity_limits_map:
            restrictions["quantity_limits"] = quantity_limits_map[medication]
            
        # Add medication-specific restrictions
        medication_restrictions = {
            "warfarin": ["INR monitoring required", "Drug interaction screening"],
            "digoxin": ["Serum level monitoring required", "Kidney function monitoring"],
            "metformin": ["Kidney function monitoring required"],
            "amiodarone": ["Thyroid function monitoring", "Liver function monitoring", "Pulmonary function screening"]
        }
        
        if medication in medication_restrictions:
            restrictions["restrictions"] = medication_restrictions[medication]
            
        return restrictions
        
    def _get_preferred_alternatives(self, medication: str, formulary_info: Dict) -> List[str]:
        """
        Get preferred alternatives for a medication
        """
        if formulary_info["is_covered"] and formulary_info["tier"] in ["Tier 1", "Tier 2"]:
            return []  # No alternatives needed for well-covered medications
            
        # Therapeutic class alternatives mapping
        alternatives_map = {
            "atorvastatin": ["simvastatin", "pravastatin", "rosuvastatin"],
            "simvastatin": ["atorvastatin", "pravastatin"],
            "apixaban": ["warfarin", "rivaroxaban"],
            "rivaroxaban": ["warfarin", "apixaban"],
            "sitagliptin": ["metformin", "empagliflozin"],
            "empagliflozin": ["metformin", "sitagliptin"]
        }
        
        return alternatives_map.get(medication, [])
        
    def _determine_coverage_status(self, formulary_info: Dict, prior_auth_info: Dict, step_therapy_info: Dict) -> str:
        """
        Determine overall coverage status
        """
        if not formulary_info["is_covered"]:
            return "NOT_COVERED"
        elif prior_auth_info["required"] and step_therapy_info["required"]:
            return "RESTRICTED_COVERAGE"
        elif prior_auth_info["required"]:
            return "PRIOR_AUTH_REQUIRED"
        elif step_therapy_info["required"]:
            return "STEP_THERAPY_REQUIRED"
        elif formulary_info["tier"] in ["Tier 1", "Tier 2"]:
            return "PREFERRED_COVERAGE"
        elif formulary_info["tier"] in ["Tier 3"]:
            return "STANDARD_COVERAGE"
        else:
            return "LIMITED_COVERAGE"
            
    def _estimate_patient_cost(self, formulary_info: Dict, prior_auth_info: Dict) -> Dict[str, Any]:
        """
        Estimate patient out-of-pocket cost
        """
        base_copay = formulary_info.get("copay", 0)
        
        # Adjust for prior auth (may increase cost if denied)
        if prior_auth_info["required"]:
            # Add potential cost if prior auth is denied
            denial_cost_impact = base_copay * 2  # Simplified calculation
        else:
            denial_cost_impact = 0
            
        return {
            "base_copay": base_copay,
            "estimated_monthly_cost": base_copay,
            "potential_cost_if_denied": base_copay + denial_cost_impact,
            "cost_certainty": "high" if not prior_auth_info["required"] else "medium"
        }
        
    def _get_detailed_prior_auth_requirements(self, medication: str) -> Dict[str, Any]:
        """
        Get detailed prior authorization requirements
        """
        # Detailed prior auth requirements by medication
        detailed_requirements = {
            "apixaban": {
                "documentation": ["Previous anticoagulant therapy records", "Contraindication to warfarin"],
                "clinical_criteria": ["Atrial fibrillation diagnosis", "CHA2DS2-VASc score ≥2"],
                "timeline": "3-5 business days",
                "approval_likelihood": "High with proper documentation",
                "alternatives": ["warfarin", "rivaroxaban"],
                "appeal_info": "Standard insurance appeal process available"
            },
            "sitagliptin": {
                "documentation": ["HbA1c levels", "Previous diabetes medication history"],
                "clinical_criteria": ["Type 2 diabetes diagnosis", "Inadequate control with metformin"],
                "timeline": "2-3 business days",
                "approval_likelihood": "Moderate",
                "alternatives": ["empagliflozin", "insulin"],
                "appeal_info": "Peer-to-peer review available"
            },
            "empagliflozin": {
                "documentation": ["Cardiovascular risk assessment", "Kidney function tests"],
                "clinical_criteria": ["Type 2 diabetes with CV risk", "eGFR >30 mL/min"],
                "timeline": "3-5 business days",
                "approval_likelihood": "High for appropriate indications",
                "alternatives": ["metformin", "sitagliptin"],
                "appeal_info": "Clinical literature review process"
            }
        }
        
        return detailed_requirements.get(medication, {
            "documentation": ["Medical records", "Previous treatment history"],
            "clinical_criteria": ["Appropriate diagnosis", "Medical necessity"],
            "timeline": "5-10 business days",
            "approval_likelihood": "Variable",
            "alternatives": ["Consult formulary for alternatives"],
            "appeal_info": "Standard appeal process"
        })
        
    def _calculate_tier_advantage(self, current_tier: str, alternative_tier: str) -> float:
        """
        Calculate tier advantage score (higher is better)
        """
        tier_scores = {
            "Tier 1": 5.0,
            "Tier 2": 4.0,
            "Tier 3": 3.0,
            "Tier 4": 2.0,
            "Tier 5": 1.0,
            "Not Covered": 0.0
        }
        
        current_score = tier_scores.get(current_tier, 0.0)
        alternative_score = tier_scores.get(alternative_tier, 0.0)
        
        return alternative_score - current_score
        
    def _calculate_cost_advantage(self, current_coverage: Dict, alternative_coverage: Dict) -> float:
        """
        Calculate cost advantage (positive means alternative is cheaper)
        """
        current_cost = current_coverage.get("copay", 0)
        alternative_cost = alternative_coverage.get("copay", 0)
        
        return current_cost - alternative_cost
        
    def _get_not_covered_template(self, medication: str) -> Dict[str, Any]:
        """
        Return template for non-covered medications
        """
        return {
            "is_covered": False,
            "tier": "Not Covered",
            "tier_description": "Not on formulary",
            "copay": 0,  # Will be full retail price
            "coverage_reason": "Medication not included in formulary",
            "confidence": "high"
        }
        
    def _get_error_coverage_template(self, medication: str, error_message: str) -> Dict[str, Any]:
        """
        Return error template for coverage lookup failures
        """
        return {
            "medication": medication,
            "is_covered": False,
            "tier": "Unknown",
            "copay": 0,
            "error": error_message,
            "coverage_status": "ERROR",
            "recommendations": ["Unable to verify coverage - contact insurance provider"]
        }
        
    def _get_timestamp(self) -> str:
        """
        Get current timestamp
        """
        from datetime import datetime
        return datetime.now().isoformat()
        
    def _initialize_formulary_database(self) -> Dict[str, Dict[str, Any]]:
        """
        Initialize comprehensive formulary database
        """
        return {
            # Statins - Generally well covered
            "atorvastatin": {
                "is_covered": True,
                "tier": "Tier 2",
                "tier_description": "Preferred generic",
                "copay": 30.00,
                "therapeutic_class": "statin",
                "alternative_names": ["lipitor"],
                "formulary_preference": "preferred"
            },
            "simvastatin": {
                "is_covered": True,
                "tier": "Tier 1",
                "tier_description": "Generic preferred",
                "copay": 10.00,
                "therapeutic_class": "statin",
                "alternative_names": ["zocor"],
                "formulary_preference": "most_preferred"
            },
            "rosuvastatin": {
                "is_covered": True,
                "tier": "Tier 2",
                "tier_description": "Preferred generic",
                "copay": 30.00,
                "therapeutic_class": "statin",
                "alternative_names": ["crestor"],
                "formulary_preference": "preferred"
            },
            "pravastatin": {
                "is_covered": True,
                "tier": "Tier 1",
                "tier_description": "Generic preferred",
                "copay": 10.00,
                "therapeutic_class": "statin",
                "alternative_names": ["pravachol"],
                "formulary_preference": "most_preferred"
            },
            
            # Anticoagulants - Mixed coverage
            "warfarin": {
                "is_covered": True,
                "tier": "Tier 1",
                "tier_description": "Generic preferred",
                "copay": 10.00,
                "therapeutic_class": "anticoagulant",
                "alternative_names": ["coumadin", "jantoven"],
                "formulary_preference": "most_preferred"
            },
            "apixaban": {
                "is_covered": True,
                "tier": "Tier 4",
                "tier_description": "Non-preferred brand",
                "copay": 150.00,
                "therapeutic_class": "anticoagulant",
                "alternative_names": ["eliquis"],
                "formulary_preference": "non_preferred"
            },
            "rivaroxaban": {
                "is_covered": True,
                "tier": "Tier 4",
                "tier_description": "Non-preferred brand",
                "copay": 150.00,
                "therapeutic_class": "anticoagulant",
                "alternative_names": ["xarelto"],
                "formulary_preference": "non_preferred"
            },
            
            # Diabetes medications - Variable coverage
            "metformin": {
                "is_covered": True,
                "tier": "Tier 1",
                "tier_description": "Generic preferred",
                "copay": 10.00,
                "therapeutic_class": "diabetes",
                "alternative_names": ["glucophage", "fortamet"],
                "formulary_preference": "most_preferred"
            },
            "sitagliptin": {
                "is_covered": True,
                "tier": "Tier 3",
                "tier_description": "Preferred brand",
                "copay": 60.00,
                "therapeutic_class": "diabetes",
                "alternative_names": ["januvia"],
                "formulary_preference": "standard"
            },
            "empagliflozin": {
                "is_covered": True,
                "tier": "Tier 4",
                "tier_description": "Non-preferred brand",
                "copay": 150.00,
                "therapeutic_class": "diabetes",
                "alternative_names": ["jardiance"],
                "formulary_preference": "non_preferred"
            },
            
            # ACE Inhibitors - Well covered
            "lisinopril": {
                "is_covered": True,
                "tier": "Tier 1",
                "tier_description": "Generic preferred",
                "copay": 10.00,
                "therapeutic_class": "ace_inhibitor",
                "alternative_names": ["prinivil", "zestril"],
                "formulary_preference": "most_preferred"
            },
            
            # Diuretics - Well covered
            "furosemide": {
                "is_covered": True,
                "tier": "Tier 1",
                "tier_description": "Generic preferred",
                "copay": 10.00,
                "therapeutic_class": "diuretic",
                "alternative_names": ["lasix"],
                "formulary_preference": "most_preferred"
            },
            "hydrochlorothiazide": {
                "is_covered": True,
                "tier": "Tier 1",
                "tier_description": "Generic preferred",
                "copay": 10.00,
                "therapeutic_class": "diuretic",
                "alternative_names": ["hctz", "microzide"],
                "formulary_preference": "most_preferred"
            },
            
            # Cardiac medications - Generally covered
            "digoxin": {
                "is_covered": True,
                "tier": "Tier 2",
                "tier_description": "Generic",
                "copay": 30.00,
                "therapeutic_class": "cardiac_glycoside",
                "alternative_names": ["lanoxin"],
                "formulary_preference": "preferred"
            },
            "amiodarone": {
                "is_covered": True,
                "tier": "Tier 2",
                "tier_description": "Generic",
                "copay": 30.00,
                "therapeutic_class": "antiarrhythmic",
                "alternative_names": ["cordarone", "pacerone"],
                "formulary_preference": "preferred"
            },
            
            # Pain medications - Generally covered
            "aspirin": {
                "is_covered": True,
                "tier": "Tier 1",
                "tier_description": "Generic preferred",
                "copay": 10.00,
                "therapeutic_class": "nsaid",
                "alternative_names": ["bayer aspirin"],
                "formulary_preference": "most_preferred"
            },
            "ibuprofen": {
                "is_covered": True,
                "tier": "Tier 1",
                "tier_description": "Generic preferred",
                "copay": 10.00,
                "therapeutic_class": "nsaid",
                "alternative_names": ["advil", "motrin"],
                "formulary_preference": "most_preferred"
            }
        }
        
    def _initialize_prior_auth_database(self) -> Dict[str, Dict[str, Any]]:
        """
        Initialize prior authorization requirements database
        """
        return {
            # Expensive brand medications typically require prior auth
            "apixaban": {
                "required": True,
                "criteria": ["Contraindication to warfarin", "Previous warfarin failure", "High bleeding risk with warfarin"],
                "documentation_required": ["Clinical notes", "Previous anticoagulant history", "Bleeding risk assessment"]
            },
            "rivaroxaban": {
                "required": True,
                "criteria": ["Contraindication to warfarin", "Previous warfarin failure", "Patient preference with clinical justification"],
                "documentation_required": ["Clinical notes", "Previous anticoagulant history", "Patient counseling documentation"]
            },
            "sitagliptin": {
                "required": True,
                "criteria": ["Inadequate control with metformin", "Metformin intolerance", "Contraindication to metformin"],
                "documentation_required": ["HbA1c levels", "Previous diabetes medication trials", "Clinical assessment"]
            },
            "empagliflozin": {
                "required": True,
                "criteria": ["Type 2 diabetes with cardiovascular disease", "Heart failure with reduced ejection fraction", "Chronic kidney disease"],
                "documentation_required": ["Cardiovascular assessment", "Kidney function tests", "Clinical indication documentation"]
            },
            
            # Medications that typically don't require prior auth
            "warfarin": {"required": False, "criteria": []},
            "metformin": {"required": False, "criteria": []},
            "lisinopril": {"required": False, "criteria": []},
            "atorvastatin": {"required": False, "criteria": []},
            "simvastatin": {"required": False, "criteria": []},
            "furosemide": {"required": False, "criteria": []},
            "hydrochlorothiazide": {"required": False, "criteria": []},
            "digoxin": {"required": False, "criteria": []},
            "aspirin": {"required": False, "criteria": []},
            "ibuprofen": {"required": False, "criteria": []}
        }
        
    def _initialize_step_therapy_protocols(self) -> List[Dict[str, Any]]:
        """
        Initialize step therapy protocols
        """
        return [
            {
                "protocol_name": "Diabetes Management Step Therapy",
                "therapeutic_class": "diabetes",
                "medications": ["sitagliptin", "empagliflozin"],
                "first_line_medications": ["metformin"],
                "requirements": [
                    "Trial of metformin for at least 3 months",
                    "Documented inadequate glucose control (HbA1c >7%)",
                    "Contraindication or intolerance to metformin"
                ]
            },
            {
                "protocol_name": "Anticoagulation Step Therapy",
                "therapeutic_class": "anticoagulant",
                "medications": ["apixaban", "rivaroxaban"],
                "first_line_medications": ["warfarin"],
                "requirements": [
                    "Trial of warfarin therapy",
                    "Documented warfarin failure or contraindication",
                    "INR instability despite adequate monitoring"
                ]
            },
            {
                "protocol_name": "Statin Step Therapy",
                "therapeutic_class": "statin",
                "medications": ["rosuvastatin"],
                "first_line_medications": ["atorvastatin", "simvastatin"],
                "requirements": [
                    "Trial of preferred statin for at least 6 weeks",
                    "Documented inadequate cholesterol control",
                    "Intolerance to preferred statin"
                ]
            }
        ]
