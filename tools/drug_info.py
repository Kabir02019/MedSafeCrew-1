"""
Drug Information API Tool - Provides comprehensive drug data and information
"""

import logging
from typing import Dict, List, Any
from crewai.tools import BaseTool

logger = logging.getLogger(__name__)

class DrugInfoAPI(BaseTool):
    """
    Tool for retrieving comprehensive drug information including categories, mechanisms, and properties
    """
    
    name: str = "DrugInfoAPI"
    description: str = "Retrieve comprehensive drug information including therapeutic categories, mechanisms of action, and drug properties"
    
    def __init__(self):
        super().__init__()
        
    def _run(self, drug_name: str) -> Dict[str, Any]:
        """
        Retrieve drug information for a given medication
        
        Args:
            drug_name: Name of the medication
            
        Returns:
            Comprehensive drug information dictionary
        """
        return self.get_drug_info(drug_name)
        
    def get_drug_info(self, drug_name: str) -> Dict[str, Any]:
        """
        Get comprehensive drug information
        
        Args:
            drug_name: Name of the medication
            
        Returns:
            Dictionary containing drug information
        """
        try:
            # Normalize drug name for lookup
            normalized_name = drug_name.lower().strip()
            
            # Get drug database each time
            drug_database = self._get_drug_database()
            
            # Direct lookup
            if normalized_name in drug_database:
                drug_info = drug_database[normalized_name].copy()
                drug_info["lookup_name"] = normalized_name
                return drug_info
                
            # Partial matching for common variations
            for db_name, drug_data in drug_database.items():
                if normalized_name in db_name or db_name in normalized_name:
                    drug_info = drug_data.copy()
                    drug_info["lookup_name"] = db_name
                    return drug_info
                    
            # Check alternative names
            for db_name, drug_data in self.drug_database.items():
                alternative_names = drug_data.get("alternative_names", [])
                if any(alt.lower() in normalized_name or normalized_name in alt.lower() 
                      for alt in alternative_names):
                    drug_info = drug_data.copy()
                    drug_info["lookup_name"] = db_name
                    return drug_info
                    
            # Return unknown drug template
            logger.warning(f"Drug information not found for: {drug_name}")
            return self._get_unknown_drug_template(drug_name)
            
        except Exception as e:
            logger.error(f"Error retrieving drug info for {drug_name}: {str(e)}")
            return self._get_error_drug_template(drug_name, str(e))
            
    def get_drugs_by_category(self, category: str) -> List[Dict[str, Any]]:
        """
        Get all drugs in a specific therapeutic category
        
        Args:
            category: Therapeutic category name
            
        Returns:
            List of drugs in the specified category
        """
        category_lower = category.lower()
        matching_drugs = []
        
        for drug_name, drug_data in self.drug_database.items():
            drug_category = drug_data.get("category", "").lower()
            if category_lower in drug_category or drug_category in category_lower:
                drug_info = drug_data.copy()
                drug_info["name"] = drug_name
                matching_drugs.append(drug_info)
                
        return matching_drugs
        
    def check_drug_properties(self, drug_name: str, property_name: str) -> Any:
        """
        Check a specific property of a drug
        
        Args:
            drug_name: Name of the medication
            property_name: Property to check
            
        Returns:
            Property value or None if not found
        """
        drug_info = self.get_drug_info(drug_name)
        return drug_info.get(property_name)
        
    def _initialize_drug_database(self) -> Dict[str, Dict[str, Any]]:
        """
        Initialize the comprehensive drug database
        """
        return {
            # Statins (Cholesterol medications)
            "atorvastatin": {
                "name": "Atorvastatin",
                "alternative_names": ["Lipitor"],
                "category": "statin",
                "therapeutic_class": "HMG-CoA reductase inhibitor",
                "mechanisms": ["hmg_coa_reductase_inhibition", "cholesterol_synthesis_inhibition"],
                "indications": ["hypercholesterolemia", "cardiovascular_disease_prevention"],
                "contraindications": ["active_liver_disease", "pregnancy", "breastfeeding"],
                "warnings": ["myopathy_risk", "liver_enzyme_elevation", "diabetes_risk"],
                "metabolism": "CYP3A4",
                "generic_available": True,
                "typical_dosing": "10-80mg daily",
                "monitoring_required": ["liver_function", "muscle_symptoms"]
            },
            "simvastatin": {
                "name": "Simvastatin",
                "alternative_names": ["Zocor"],
                "category": "statin",
                "therapeutic_class": "HMG-CoA reductase inhibitor",
                "mechanisms": ["hmg_coa_reductase_inhibition", "cholesterol_synthesis_inhibition"],
                "indications": ["hypercholesterolemia", "cardiovascular_disease_prevention"],
                "contraindications": ["active_liver_disease", "pregnancy", "concurrent_strong_cyp3a4_inhibitors"],
                "warnings": ["myopathy_risk", "rhabdomyolysis_risk", "liver_enzyme_elevation"],
                "metabolism": "CYP3A4",
                "generic_available": True,
                "typical_dosing": "5-40mg daily",
                "monitoring_required": ["liver_function", "muscle_symptoms", "drug_interactions"]
            },
            "rosuvastatin": {
                "name": "Rosuvastatin",
                "alternative_names": ["Crestor"],
                "category": "statin",
                "therapeutic_class": "HMG-CoA reductase inhibitor",
                "mechanisms": ["hmg_coa_reductase_inhibition", "cholesterol_synthesis_inhibition"],
                "indications": ["hypercholesterolemia", "cardiovascular_disease_prevention"],
                "contraindications": ["active_liver_disease", "pregnancy", "breastfeeding"],
                "warnings": ["myopathy_risk", "proteinuria", "hematuria"],
                "metabolism": "Minimal CYP metabolism",
                "generic_available": True,
                "typical_dosing": "5-40mg daily",
                "monitoring_required": ["liver_function", "muscle_symptoms", "kidney_function"]
            },
            "pravastatin": {
                "name": "Pravastatin",
                "alternative_names": ["Pravachol"],
                "category": "statin",
                "therapeutic_class": "HMG-CoA reductase inhibitor",
                "mechanisms": ["hmg_coa_reductase_inhibition", "cholesterol_synthesis_inhibition"],
                "indications": ["hypercholesterolemia", "cardiovascular_disease_prevention"],
                "contraindications": ["active_liver_disease", "pregnancy", "breastfeeding"],
                "warnings": ["myopathy_risk", "liver_enzyme_elevation"],
                "metabolism": "Non-CYP metabolism",
                "generic_available": True,
                "typical_dosing": "10-80mg daily",
                "monitoring_required": ["liver_function", "muscle_symptoms"]
            },
            
            # Anticoagulants
            "warfarin": {
                "name": "Warfarin",
                "alternative_names": ["Coumadin", "Jantoven"],
                "category": "anticoagulant",
                "therapeutic_class": "Vitamin K antagonist",
                "mechanisms": ["vitamin_k_antagonism", "clotting_factor_inhibition"],
                "indications": ["atrial_fibrillation", "venous_thromboembolism", "mechanical_heart_valves"],
                "contraindications": ["active_bleeding", "pregnancy", "severe_liver_disease"],
                "warnings": ["bleeding_risk", "teratogenicity", "drug_interactions"],
                "metabolism": "CYP2C9, CYP1A2, CYP3A4",
                "generic_available": True,
                "typical_dosing": "2-10mg daily (INR-guided)",
                "monitoring_required": ["INR", "bleeding_signs", "drug_interactions"]
            },
            "apixaban": {
                "name": "Apixaban",
                "alternative_names": ["Eliquis"],
                "category": "anticoagulant",
                "therapeutic_class": "Direct Factor Xa inhibitor",
                "mechanisms": ["factor_xa_inhibition", "anticoagulation"],
                "indications": ["atrial_fibrillation", "venous_thromboembolism"],
                "contraindications": ["active_bleeding", "severe_liver_disease"],
                "warnings": ["bleeding_risk", "spinal_hematoma"],
                "metabolism": "CYP3A4, P-glycoprotein",
                "generic_available": False,
                "typical_dosing": "2.5-10mg twice daily",
                "monitoring_required": ["bleeding_signs", "kidney_function"]
            },
            "rivaroxaban": {
                "name": "Rivaroxaban",
                "alternative_names": ["Xarelto"],
                "category": "anticoagulant",
                "therapeutic_class": "Direct Factor Xa inhibitor",
                "mechanisms": ["factor_xa_inhibition", "anticoagulation"],
                "indications": ["atrial_fibrillation", "venous_thromboembolism"],
                "contraindications": ["active_bleeding", "severe_liver_disease"],
                "warnings": ["bleeding_risk", "spinal_hematoma"],
                "metabolism": "CYP3A4, CYP2J2",
                "generic_available": False,
                "typical_dosing": "10-20mg daily",
                "monitoring_required": ["bleeding_signs", "kidney_function"]
            },
            
            # Diabetes medications
            "metformin": {
                "name": "Metformin",
                "alternative_names": ["Glucophage", "Fortamet"],
                "category": "diabetes",
                "therapeutic_class": "Biguanide",
                "mechanisms": ["glucose_production_inhibition", "insulin_sensitivity_improvement"],
                "indications": ["type_2_diabetes", "prediabetes", "PCOS"],
                "contraindications": ["severe_kidney_disease", "metabolic_acidosis", "dehydration"],
                "warnings": ["lactic_acidosis", "vitamin_b12_deficiency", "gastrointestinal_effects"],
                "metabolism": "Minimal metabolism",
                "generic_available": True,
                "typical_dosing": "500-2000mg daily",
                "monitoring_required": ["kidney_function", "vitamin_b12", "lactic_acid"]
            },
            "sitagliptin": {
                "name": "Sitagliptin",
                "alternative_names": ["Januvia"],
                "category": "diabetes",
                "therapeutic_class": "DPP-4 inhibitor",
                "mechanisms": ["dpp4_inhibition", "incretin_enhancement"],
                "indications": ["type_2_diabetes"],
                "contraindications": ["type_1_diabetes", "diabetic_ketoacidosis"],
                "warnings": ["pancreatitis", "heart_failure", "severe_joint_pain"],
                "metabolism": "Minimal metabolism",
                "generic_available": False,
                "typical_dosing": "100mg daily",
                "monitoring_required": ["pancreatic_function", "heart_failure_signs"]
            },
            "empagliflozin": {
                "name": "Empagliflozin",
                "alternative_names": ["Jardiance"],
                "category": "diabetes",
                "therapeutic_class": "SGLT2 inhibitor",
                "mechanisms": ["sglt2_inhibition", "glucose_excretion_enhancement"],
                "indications": ["type_2_diabetes", "heart_failure", "chronic_kidney_disease"],
                "contraindications": ["type_1_diabetes", "severe_kidney_disease"],
                "warnings": ["ketoacidosis", "genital_infections", "dehydration"],
                "metabolism": "Minimal metabolism",
                "generic_available": False,
                "typical_dosing": "10-25mg daily",
                "monitoring_required": ["ketones", "genital_infections", "kidney_function"]
            },
            
            # ACE Inhibitors
            "lisinopril": {
                "name": "Lisinopril",
                "alternative_names": ["Prinivil", "Zestril"],
                "category": "ace_inhibitor",
                "therapeutic_class": "ACE inhibitor",
                "mechanisms": ["ace_inhibition", "angiotensin_ii_reduction"],
                "indications": ["hypertension", "heart_failure", "post_mi"],
                "contraindications": ["pregnancy", "angioedema_history", "bilateral_renal_artery_stenosis"],
                "warnings": ["hyperkalemia", "kidney_dysfunction", "hypotension"],
                "metabolism": "No metabolism",
                "generic_available": True,
                "typical_dosing": "2.5-40mg daily",
                "monitoring_required": ["kidney_function", "potassium", "blood_pressure"]
            },
            
            # Diuretics
            "furosemide": {
                "name": "Furosemide",
                "alternative_names": ["Lasix"],
                "category": "diuretic",
                "therapeutic_class": "Loop diuretic",
                "mechanisms": ["na_k_cl_transporter_inhibition", "diuresis"],
                "indications": ["edema", "hypertension", "heart_failure"],
                "contraindications": ["anuria", "severe_electrolyte_depletion"],
                "warnings": ["dehydration", "electrolyte_imbalance", "ototoxicity"],
                "metabolism": "Minimal metabolism",
                "generic_available": True,
                "typical_dosing": "20-80mg daily",
                "monitoring_required": ["electrolytes", "kidney_function", "hearing"]
            },
            "hydrochlorothiazide": {
                "name": "Hydrochlorothiazide",
                "alternative_names": ["HCTZ", "Microzide"],
                "category": "diuretic",
                "therapeutic_class": "Thiazide diuretic",
                "mechanisms": ["na_cl_transporter_inhibition", "diuresis"],
                "indications": ["hypertension", "edema"],
                "contraindications": ["anuria", "severe_kidney_disease"],
                "warnings": ["electrolyte_imbalance", "hyperuricemia", "photosensitivity"],
                "metabolism": "Minimal metabolism",
                "generic_available": True,
                "typical_dosing": "12.5-50mg daily",
                "monitoring_required": ["electrolytes", "uric_acid", "kidney_function"]
            },
            
            # Cardiac medications
            "digoxin": {
                "name": "Digoxin",
                "alternative_names": ["Lanoxin"],
                "category": "cardiac_glycoside",
                "therapeutic_class": "Cardiac glycoside",
                "mechanisms": ["na_k_atpase_inhibition", "positive_inotrope"],
                "indications": ["heart_failure", "atrial_fibrillation"],
                "contraindications": ["ventricular_fibrillation", "ventricular_tachycardia"],
                "warnings": ["toxicity_risk", "narrow_therapeutic_index", "drug_interactions"],
                "metabolism": "Minimal metabolism",
                "generic_available": True,
                "typical_dosing": "0.125-0.25mg daily",
                "monitoring_required": ["digoxin_level", "kidney_function", "electrolytes"]
            },
            "amiodarone": {
                "name": "Amiodarone",
                "alternative_names": ["Cordarone", "Pacerone"],
                "category": "antiarrhythmic",
                "therapeutic_class": "Class III antiarrhythmic",
                "mechanisms": ["potassium_channel_blocking", "multiple_ion_channel_effects"],
                "indications": ["ventricular_arrhythmias", "atrial_fibrillation"],
                "contraindications": ["sinus_bradycardia", "av_block", "thyroid_disorders"],
                "warnings": ["pulmonary_toxicity", "thyroid_dysfunction", "liver_toxicity"],
                "metabolism": "CYP3A4, CYP2C8",
                "generic_available": True,
                "typical_dosing": "100-400mg daily",
                "monitoring_required": ["thyroid_function", "liver_function", "pulmonary_function"]
            },
            
            # Pain medications
            "aspirin": {
                "name": "Aspirin",
                "alternative_names": ["ASA", "Acetylsalicylic acid"],
                "category": "nsaid",
                "therapeutic_class": "Salicylate NSAID",
                "mechanisms": ["cox_inhibition", "platelet_aggregation_inhibition"],
                "indications": ["pain", "inflammation", "cardiovascular_protection"],
                "contraindications": ["active_bleeding", "severe_kidney_disease", "children_with_viral_illness"],
                "warnings": ["bleeding_risk", "reye_syndrome", "gastrointestinal_ulceration"],
                "metabolism": "Hydrolysis to salicylic acid",
                "generic_available": True,
                "typical_dosing": "81-325mg daily",
                "monitoring_required": ["bleeding_signs", "kidney_function", "gastrointestinal_symptoms"]
            },
            "ibuprofen": {
                "name": "Ibuprofen",
                "alternative_names": ["Advil", "Motrin"],
                "category": "nsaid",
                "therapeutic_class": "NSAID",
                "mechanisms": ["cox_inhibition", "anti_inflammatory"],
                "indications": ["pain", "inflammation", "fever"],
                "contraindications": ["active_bleeding", "severe_heart_failure", "severe_kidney_disease"],
                "warnings": ["cardiovascular_risk", "gastrointestinal_bleeding", "kidney_dysfunction"],
                "metabolism": "CYP2C9",
                "generic_available": True,
                "typical_dosing": "200-800mg every 6-8 hours",
                "monitoring_required": ["kidney_function", "cardiovascular_status", "gastrointestinal_symptoms"]
            }
        }
        
    def _get_unknown_drug_template(self, drug_name: str) -> Dict[str, Any]:
        """
        Return template for unknown drugs
        """
        return {
            "name": drug_name,
            "alternative_names": [],
            "category": "unknown",
            "therapeutic_class": "Unknown",
            "mechanisms": ["unknown"],
            "indications": ["Unknown indication"],
            "contraindications": ["Unknown - consult drug reference"],
            "warnings": ["Unknown - consult drug reference"],
            "metabolism": "Unknown",
            "generic_available": None,
            "typical_dosing": "Unknown - consult prescribing information",
            "monitoring_required": ["Standard monitoring recommended"],
            "lookup_status": "not_found",
            "error_message": f"Drug information not available for {drug_name}"
        }
        
    def _get_error_drug_template(self, drug_name: str, error_message: str) -> Dict[str, Any]:
        """
        Return template for error cases
        """
        return {
            "name": drug_name,
            "alternative_names": [],
            "category": "error",
            "therapeutic_class": "Error",
            "mechanisms": ["error"],
            "indications": ["Error retrieving information"],
            "contraindications": ["Error - consult healthcare provider"],
            "warnings": ["Error - consult healthcare provider"],
            "metabolism": "Error",
            "generic_available": None,
            "typical_dosing": "Error - consult prescribing information",
            "monitoring_required": ["Consult healthcare provider"],
            "lookup_status": "error",
            "error_message": error_message
        }
