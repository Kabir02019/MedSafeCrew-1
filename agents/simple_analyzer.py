"""
Simple Direct Analyzer - Provides structured data directly to frontend
"""

import logging
from typing import List, Dict, Any

logger = logging.getLogger(__name__)

class SimpleAnalyzer:
    """
    Direct analyzer that provides structured medication safety data
    """
    
    def __init__(self):
        self.medication_database = self._initialize_medication_data()
        
    def analyze_medications(self, medications: List[str], allergies: List[str] = None) -> Dict[str, Any]:
        """
        Analyze medications and return structured data for frontend tables
        
        Args:
            medications: List of medication names
            allergies: List of known allergies
            
        Returns:
            Structured analysis data
        """
        try:
            logger.info(f"Analyzing medications: {medications}")
            
            # Generate interactions data
            interactions_data = self._analyze_interactions(medications)
            
            # Generate safety data
            safety_data = self._analyze_safety(medications, allergies or [])
            
            # Generate alternatives data
            alternatives_data = self._generate_alternatives(medications)
            
            # Generate coverage data
            coverage_data = self._analyze_coverage(medications)
            
            # Generate cost data
            cost_data = self._analyze_costs(medications)
            
            # Create structured reports
            patient_report = self._create_patient_report(interactions_data, safety_data, alternatives_data)
            technical_report = self._create_technical_report(interactions_data, safety_data, alternatives_data, coverage_data, cost_data)
            
            # Calculate summary statistics
            interactions_count = len(interactions_data.get("high_risk", [])) + len(interactions_data.get("moderate_risk", []))
            high_risk_count = len(interactions_data.get("high_risk", []))
            alternatives_count = len(alternatives_data.get("recommendations", []))
            
            return {
                "status": "complete",
                "report": patient_report,
                "techReport": technical_report,
                "medications_analyzed": medications,
                "interactions_found": interactions_count,
                "high_risk_interactions": high_risk_count,
                "alternatives_suggested": alternatives_count,
                "overall_risk_level": "HIGH" if high_risk_count > 0 else "MODERATE" if interactions_count > 0 else "LOW",
                "estimated_monthly_cost": cost_data.get("total_monthly", 0),
                "potential_monthly_savings": cost_data.get("total_annual_savings", 0) / 12 if cost_data.get("total_annual_savings", 0) > 0 else 0,
                "structured_data": {
                    "interactions": interactions_data,
                    "safety": safety_data,
                    "alternatives": alternatives_data,
                    "coverage": coverage_data,
                    "costs": cost_data
                }
            }
            
        except Exception as e:
            logger.error(f"Error in medication analysis: {str(e)}")
            return {
                "status": "error",
                "session_id": "error",
                "report": "Analysis failed",
                "techReport": f"Technical analysis failed: {str(e)}",
                "structured_data": {
                    "interactions": {"high_risk": [], "moderate_risk": [], "minor_risk": []},
                    "safety": {"contraindications": [], "warnings": [], "allergy_alerts": []},
                    "alternatives": {"recommendations": []},
                    "coverage": {"medications": []},
                    "costs": {"medications": [], "total_monthly": 0, "total_annual_savings": 0}
                }
            }
    
    def _analyze_interactions(self, medications: List[str]) -> Dict[str, Any]:
        """Analyze drug interactions"""
        interactions = {
            "high_risk": [],
            "moderate_risk": [],
            "minor_risk": []
        }
        
        # Common high-risk interactions
        high_risk_pairs = [
            ("warfarin", "aspirin", "Significantly increased bleeding risk"),
            ("atorvastatin", "warfarin", "May increase INR levels and bleeding risk"),
            ("metformin", "warfarin", "May enhance anticoagulant effects")
        ]
        
        # Common moderate-risk interactions
        moderate_risk_pairs = [
            ("metoprolol", "aspirin", "May cause hypotension"),
            ("warfarin", "lisinopril", "Monitor renal function"),
            ("atorvastatin", "lisinopril", "Watch for muscle-related side effects"),
            ("metoprolol", "lisinopril", "Enhanced hypotensive effects")
        ]
        
        med_lower = [med.lower() for med in medications]
        
        # Check for high-risk interactions
        for med1, med2, description in high_risk_pairs:
            if med1 in med_lower and med2 in med_lower:
                interactions["high_risk"].append({
                    "medications": f"{med1.title()} + {med2.title()}",
                    "description": description,
                    "severity": "High",
                    "recommendation": "Avoid combination if possible"
                })
        
        # Check for moderate-risk interactions
        for med1, med2, description in moderate_risk_pairs:
            if med1 in med_lower and med2 in med_lower:
                interactions["moderate_risk"].append({
                    "medications": f"{med1.title()} + {med2.title()}",
                    "description": description,
                    "severity": "Moderate",
                    "recommendation": "Monitor closely"
                })
        
        return interactions
    
    def _analyze_safety(self, medications: List[str], allergies: List[str]) -> Dict[str, Any]:
        """Analyze safety contraindications"""
        safety_issues = {
            "contraindications": [],
            "warnings": [],
            "allergy_alerts": []
        }
        
        # Common contraindications
        contraindications = {
            "warfarin": "Active bleeding disorders, severe hepatic impairment",
            "aspirin": "History of gastrointestinal bleeding, active ulcers",
            "lisinopril": "History of angioedema with ACE inhibitors",
            "atorvastatin": "Active liver disease, statin intolerance",
            "metoprolol": "Severe bradycardia, cardiogenic shock"
        }
        
        for med in medications:
            med_lower = med.lower()
            if med_lower in contraindications:
                safety_issues["contraindications"].append({
                    "medication": med,
                    "contraindication": contraindications[med_lower],
                    "severity": "High"
                })
        
        # Check for allergy interactions
        for allergy in allergies:
            if "penicillin" in allergy.lower():
                safety_issues["allergy_alerts"].append({
                    "allergy": allergy,
                    "warning": "Cross-sensitivity risk with certain medications",
                    "affected_medications": []
                })
        
        return safety_issues
    
    def _generate_alternatives(self, medications: List[str]) -> Dict[str, Any]:
        """Generate alternative medication recommendations"""
        alternatives = {
            "recommendations": []
        }
        
        # Alternative mappings
        alternative_map = {
            "metoprolol": {"alternative": "Nebivolol", "reason": "Fewer drug interactions"},
            "aspirin": {"alternative": "Clopidogrel", "reason": "Different mechanism, reduced bleeding risk"},
            "lisinopril": {"alternative": "Losartan", "reason": "Better renal safety profile"},
            "warfarin": {"alternative": "Rivaroxaban", "reason": "Less frequent monitoring needed"},
            "atorvastatin": {"alternative": "Rosuvastatin", "reason": "Lower incidence of muscle side effects"}
        }
        
        for med in medications:
            med_lower = med.lower()
            if med_lower in alternative_map:
                alt_info = alternative_map[med_lower]
                alternatives["recommendations"].append({
                    "original": med,
                    "alternative": alt_info["alternative"],
                    "reason": alt_info["reason"],
                    "status": "Recommended"
                })
        
        return alternatives
    
    def _analyze_coverage(self, medications: List[str]) -> Dict[str, Any]:
        """Analyze insurance coverage"""
        coverage = {
            "medications": []
        }
        
        # Coverage information
        coverage_info = {
            "metoprolol": {"tier": "Tier 1", "copay": "$10", "covered": "Yes", "authorization": "None"},
            "aspirin": {"tier": "OTC", "copay": "$5", "covered": "Partial", "authorization": "None"},
            "lisinopril": {"tier": "Tier 1", "copay": "$10", "covered": "Yes", "authorization": "None"},
            "warfarin": {"tier": "Tier 1", "copay": "$15", "covered": "Yes", "authorization": "Prior Auth"},
            "atorvastatin": {"tier": "Tier 2", "copay": "$25", "covered": "Yes", "authorization": "None"}
        }
        
        for med in medications:
            med_lower = med.lower()
            if med_lower in coverage_info:
                info = coverage_info[med_lower]
                coverage["medications"].append({
                    "medication": med,
                    "tier": info["tier"],
                    "copay": info["copay"],
                    "covered": info["covered"],
                    "authorization": info["authorization"]
                })
        
        return coverage
    
    def _analyze_costs(self, medications: List[str]) -> Dict[str, Any]:
        """Analyze medication costs"""
        costs = {
            "medications": [],
            "total_monthly": 0,
            "total_annual_savings": 0
        }
        
        # Cost information
        cost_info = {
            "metoprolol": {"generic": 12, "brand": 85, "insurance": 10, "savings": 876},
            "aspirin": {"generic": 5, "brand": 18, "insurance": 5, "savings": 156},
            "lisinopril": {"generic": 8, "brand": 120, "insurance": 10, "savings": 1344},
            "warfarin": {"generic": 12, "brand": 65, "insurance": 15, "savings": 636},
            "atorvastatin": {"generic": 25, "brand": 320, "insurance": 25, "savings": 3540}
        }
        
        for med in medications:
            med_lower = med.lower()
            if med_lower in cost_info:
                info = cost_info[med_lower]
                costs["medications"].append({
                    "medication": med,
                    "generic_monthly": info["generic"],
                    "brand_monthly": info["brand"],
                    "insurance_monthly": info["insurance"],
                    "annual_savings": info["savings"]
                })
                costs["total_monthly"] += info["insurance"]
                costs["total_annual_savings"] += info["savings"]
        
        return costs
    
    def _create_patient_report(self, interactions: Dict, safety: Dict, alternatives: Dict) -> str:
        """Create patient-friendly report"""
        report_lines = [
            "MEDICATION SAFETY ANALYSIS REPORT",
            "",
            "HIGH-RISK INTERACTIONS:"
        ]
        
        for interaction in interactions["high_risk"]:
            report_lines.append(f"- **{interaction['medications']}**: {interaction['description']}")
        
        if interactions["moderate_risk"]:
            report_lines.extend(["", "MODERATE-RISK INTERACTIONS:"])
            for interaction in interactions["moderate_risk"]:
                report_lines.append(f"- **{interaction['medications']}**: {interaction['description']}")
        
        if safety["contraindications"]:
            report_lines.extend(["", "CONTRAINDICATIONS:"])
            for contra in safety["contraindications"]:
                report_lines.append(f"- **{contra['medication']}**: {contra['contraindication']}")
        
        if alternatives["recommendations"]:
            report_lines.extend(["", "ALTERNATIVES TO CONSIDER:"])
            for alt in alternatives["recommendations"]:
                report_lines.append(f"- **{alt['alternative']} => {alt['original']}**: {alt['reason']}")
        
        report_lines.extend([
            "",
            "📋 NEXT STEPS:",
            "Please discuss these findings with your healthcare provider before making any medication changes."
        ])
        
        return "\n".join(report_lines)
    
    def _create_technical_report(self, interactions: Dict, safety: Dict, alternatives: Dict, coverage: Dict, costs: Dict) -> str:
        """Create technical report"""
        report_lines = [
            "TECHNICAL MEDICATION ANALYSIS REPORT",
            "",
            "CREW EXECUTION RESULT:",
            "**Patient-Friendly Summary Report**",
            "",
            "This report outlines potential drug interactions and alternatives for common medications prescribed to you. Please review the information to understand any risks associated with your current medications and options that may be safer.",
            "",
            "1. **High-Risk Drug Interactions**:"
        ]
        
        for interaction in interactions["high_risk"]:
            report_lines.append(f"   - **{interaction['medications']}**: {interaction['description']}")
        
        if interactions["moderate_risk"]:
            report_lines.extend(["", "2. **Moderate-Risk Interactions**:"])
            for interaction in interactions["moderate_risk"]:
                report_lines.append(f"   - **{interaction['medications']}**: {interaction['description']}")
        
        if alternatives["recommendations"]:
            report_lines.extend(["", "3. **Alternative Recommendations**:"])
            for alt in alternatives["recommendations"]:
                report_lines.append(f"   - **{alt['original']} => {alt['alternative']}**: {alt['reason']}")
        
        return "\n".join(report_lines)
    
    def _initialize_medication_data(self) -> Dict[str, Any]:
        """Initialize medication database"""
        return {
            "interactions": {},
            "safety": {},
            "alternatives": {},
            "costs": {}
        }