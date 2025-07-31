"""
Cost Calculator Tool - Calculates medication costs, copays, and financial impact
"""

import logging
from typing import Dict, List, Any, Optional
from crewai.tools import BaseTool
import os

logger = logging.getLogger(__name__)

class CostCalculatorTool(BaseTool):
    """
    Tool for calculating comprehensive medication costs including copays, deductibles, and savings
    """
    
    name: str = "CostCalculatorTool"
    description: str = "Calculate medication costs, insurance copays, deductibles, and identify cost-saving opportunities"
    
    def __init__(self):
        super().__init__()
        
    def _run(self, medication: str, coverage_info: Dict[str, Any] = None) -> Dict[str, Any]:
        """
        Calculate medication cost with insurance coverage
        
        Args:
            medication: Medication name
            coverage_info: Insurance coverage information
            
        Returns:
            Comprehensive cost analysis
        """
        return self.calculate_medication_cost(medication, coverage_info or {})
        
    def calculate_medication_cost(self, medication: str, coverage_info: Dict[str, Any]) -> Dict[str, Any]:
        """
        Calculate comprehensive medication cost analysis
        
        Args:
            medication: Medication name
            coverage_info: Insurance coverage details
            
        Returns:
            Detailed cost breakdown and analysis
        """
        try:
            logger.info(f"Calculating costs for {medication}")
            
            # Normalize medication name
            med_normalized = medication.lower().strip()
            
            # Get base medication pricing
            pricing_info = self._get_medication_pricing(med_normalized)
            
            # Calculate insurance-adjusted costs
            insurance_calculation = self._calculate_insurance_costs(pricing_info, coverage_info)
            
            # Check for generic alternatives and savings
            generic_analysis = self._analyze_generic_savings(med_normalized, pricing_info)
            
            # Calculate annual and monthly projections
            cost_projections = self._calculate_cost_projections(insurance_calculation)
            
            # Identify cost-saving opportunities
            savings_opportunities = self._identify_savings_opportunities(
                med_normalized, pricing_info, insurance_calculation, generic_analysis
            )
            
            # Compile comprehensive cost analysis
            cost_analysis = {
                "medication": medication,
                "retail_price": pricing_info["retail_price"],
                "monthly_cost": insurance_calculation["patient_monthly_cost"],
                "copay": insurance_calculation["copay"],
                "deductible_impact": insurance_calculation["deductible_contribution"],
                "formulary_tier": coverage_info.get("formulary_tier", "Not Listed"),
                "insurance_coverage_percentage": insurance_calculation["coverage_percentage"],
                "generic_available": generic_analysis["generic_available"],
                "generic_savings": generic_analysis["potential_savings"],
                "cost_projections": cost_projections,
                "savings_opportunities": savings_opportunities,
                "cost_category": self._categorize_cost(insurance_calculation["patient_monthly_cost"]),
                "affordability_assessment": self._assess_affordability(insurance_calculation["patient_monthly_cost"]),
                "calculation_metadata": {
                    "calculation_date": self._get_timestamp(),
                    "data_source": "MedSafe Cost Database",
                    "confidence": pricing_info.get("confidence", "medium")
                }
            }
            
            logger.info(f"Cost calculation completed: ${insurance_calculation['patient_monthly_cost']:.2f}/month")
            return cost_analysis
            
        except Exception as e:
            logger.error(f"Error calculating cost for {medication}: {str(e)}")
            return self._get_error_cost_template(medication, str(e))
            
    def calculate_regimen_cost(self, medications: List[str], coverage_info: Dict[str, Any]) -> Dict[str, Any]:
        """
        Calculate total cost for a medication regimen
        
        Args:
            medications: List of medications
            coverage_info: Insurance coverage information
            
        Returns:
            Regimen cost analysis
        """
        try:
            individual_costs = {}
            total_monthly = 0.0
            total_retail = 0.0
            total_savings_potential = 0.0
            
            for medication in medications:
                med_cost = self.calculate_medication_cost(medication, coverage_info)
                individual_costs[medication] = med_cost
                
                total_monthly += med_cost.get("monthly_cost", 0.0)
                total_retail += med_cost.get("retail_price", 0.0)
                total_savings_potential += med_cost.get("generic_savings", 0.0)
                
            regimen_analysis = {
                "medications": medications,
                "individual_costs": individual_costs,
                "total_monthly_cost": total_monthly,
                "total_retail_value": total_retail,
                "total_insurance_savings": total_retail - total_monthly,
                "generic_savings_potential": total_savings_potential,
                "annual_cost": total_monthly * 12,
                "cost_distribution": self._analyze_cost_distribution(individual_costs),
                "optimization_score": self._calculate_optimization_score(individual_costs),
                "regimen_affordability": self._assess_regimen_affordability(total_monthly)
            }
            
            return regimen_analysis
            
        except Exception as e:
            logger.error(f"Error calculating regimen cost: {str(e)}")
            return {"error": str(e), "medications": medications}
            
    def compare_medication_costs(self, original_med: str, alternative_meds: List[str], 
                                coverage_info: Dict[str, Any]) -> Dict[str, Any]:
        """
        Compare costs between original medication and alternatives
        
        Args:
            original_med: Original medication name
            alternative_meds: List of alternative medications
            coverage_info: Insurance coverage information
            
        Returns:
            Cost comparison analysis
        """
        try:
            # Calculate cost for original medication
            original_cost = self.calculate_medication_cost(original_med, coverage_info)
            
            # Calculate costs for alternatives
            alternative_costs = []
            for alt_med in alternative_meds:
                alt_cost = self.calculate_medication_cost(alt_med, coverage_info)
                alt_cost["potential_savings"] = original_cost["monthly_cost"] - alt_cost["monthly_cost"]
                alt_cost["savings_percentage"] = (
                    (original_cost["monthly_cost"] - alt_cost["monthly_cost"]) / 
                    original_cost["monthly_cost"] * 100
                ) if original_cost["monthly_cost"] > 0 else 0
                alternative_costs.append(alt_cost)
                
            # Sort alternatives by cost savings
            alternative_costs.sort(key=lambda x: x.get("potential_savings", 0), reverse=True)
            
            # Generate comparison summary
            best_alternative = alternative_costs[0] if alternative_costs else None
            
            comparison_analysis = {
                "original_medication": {
                    "name": original_med,
                    "monthly_cost": original_cost["monthly_cost"],
                    "annual_cost": original_cost["monthly_cost"] * 12
                },
                "alternatives": alternative_costs,
                "best_alternative": {
                    "medication": best_alternative["medication"] if best_alternative else None,
                    "monthly_savings": best_alternative.get("potential_savings", 0) if best_alternative else 0,
                    "annual_savings": (best_alternative.get("potential_savings", 0) * 12) if best_alternative else 0,
                    "percentage_savings": best_alternative.get("savings_percentage", 0) if best_alternative else 0
                },
                "cost_comparison_summary": self._generate_comparison_summary(original_cost, alternative_costs)
            }
            
            return comparison_analysis
            
        except Exception as e:
            logger.error(f"Error comparing medication costs: {str(e)}")
            return {"error": str(e)}
            
    def _get_medication_pricing(self, medication: str) -> Dict[str, Any]:
        """
        Get base pricing information for a medication
        """
        # Check if medication exists in cost database
        if medication in self.cost_database:
            pricing = self.cost_database[medication].copy()
            pricing["confidence"] = "high"
            return pricing
            
        # Check for partial matches
        for med_name, pricing_data in self.cost_database.items():
            if medication in med_name or med_name in medication:
                pricing = pricing_data.copy()
                pricing["confidence"] = "medium"
                return pricing
                
        # Return estimated pricing for unknown medications
        return self._estimate_medication_pricing(medication)
        
    def _calculate_insurance_costs(self, pricing_info: Dict, coverage_info: Dict) -> Dict[str, Any]:
        """
        Calculate insurance-adjusted costs
        """
        retail_price = pricing_info.get("retail_price", 100.0)
        formulary_tier = coverage_info.get("formulary_tier", "Not Listed")
        
        # Get tier-based copay structure
        tier_info = self.insurance_tiers.get(formulary_tier.lower(), self.insurance_tiers["not_covered"])
        
        # Calculate copay
        if tier_info["copay_type"] == "fixed":
            copay = tier_info["copay_amount"]
        else:  # percentage
            copay = retail_price * (tier_info["copay_amount"] / 100)
            copay = min(copay, tier_info.get("max_copay", copay))
            
        # Calculate deductible impact
        deductible_contribution = 0.0
        if coverage_info.get("deductible_applies", True) and not coverage_info.get("deductible_met", False):
            deductible_contribution = min(retail_price * 0.3, 50.0)  # Simplified deductible calculation
            
        # Calculate patient responsibility
        patient_cost = copay + deductible_contribution
        
        # Calculate coverage percentage
        coverage_percentage = ((retail_price - patient_cost) / retail_price * 100) if retail_price > 0 else 0
        
        return {
            "retail_price": retail_price,
            "copay": copay,
            "deductible_contribution": deductible_contribution,
            "patient_monthly_cost": patient_cost,
            "insurance_pays": retail_price - patient_cost,
            "coverage_percentage": max(0, coverage_percentage),
            "tier_info": tier_info
        }
        
    def _analyze_generic_savings(self, medication: str, pricing_info: Dict) -> Dict[str, Any]:
        """
        Analyze potential savings from generic alternatives
        """
        generic_analysis = {
            "generic_available": False,
            "generic_name": None,
            "brand_price": pricing_info.get("retail_price", 0),
            "generic_price": 0,
            "potential_savings": 0,
            "savings_percentage": 0
        }
        
        # Check if generic version exists
        if medication in self.generic_pricing:
            generic_info = self.generic_pricing[medication]
            generic_analysis.update({
                "generic_available": True,
                "generic_name": generic_info["generic_name"],
                "generic_price": generic_info["generic_price"],
                "potential_savings": pricing_info["retail_price"] - generic_info["generic_price"],
                "savings_percentage": (
                    (pricing_info["retail_price"] - generic_info["generic_price"]) / 
                    pricing_info["retail_price"] * 100
                ) if pricing_info["retail_price"] > 0 else 0
            })
            
        return generic_analysis
        
    def _calculate_cost_projections(self, insurance_calculation: Dict) -> Dict[str, Any]:
        """
        Calculate cost projections over different time periods
        """
        monthly_cost = insurance_calculation["patient_monthly_cost"]
        
        return {
            "monthly": monthly_cost,
            "quarterly": monthly_cost * 3,
            "semi_annual": monthly_cost * 6,
            "annual": monthly_cost * 12,
            "five_year": monthly_cost * 12 * 5,
            "lifetime_estimate": monthly_cost * 12 * 20  # 20-year estimate
        }
        
    def _identify_savings_opportunities(self, medication: str, pricing_info: Dict, 
                                      insurance_calc: Dict, generic_analysis: Dict) -> List[Dict[str, Any]]:
        """
        Identify specific cost-saving opportunities
        """
        opportunities = []
        
        # Generic substitution opportunity
        if generic_analysis["generic_available"] and generic_analysis["potential_savings"] > 10:
            opportunities.append({
                "type": "GENERIC_SUBSTITUTION",
                "description": f"Switch to generic {generic_analysis['generic_name']}",
                "monthly_savings": generic_analysis["potential_savings"],
                "annual_savings": generic_analysis["potential_savings"] * 12,
                "implementation": "Easy - consult prescriber",
                "confidence": "high"
            })
            
        # Mail-order pharmacy opportunity
        monthly_cost = insurance_calc["patient_monthly_cost"]
        if monthly_cost > 30:
            mail_order_savings = monthly_cost * 0.15  # 15% savings estimate
            opportunities.append({
                "type": "MAIL_ORDER_PHARMACY",
                "description": "Use mail-order pharmacy for 90-day supply",
                "monthly_savings": mail_order_savings,
                "annual_savings": mail_order_savings * 12,
                "implementation": "Moderate - setup required",
                "confidence": "medium"
            })
            
        # Patient assistance program opportunity
        if monthly_cost > 75:
            opportunities.append({
                "type": "PATIENT_ASSISTANCE_PROGRAM",
                "description": "Apply for manufacturer assistance program",
                "monthly_savings": monthly_cost * 0.8,  # Up to 80% savings
                "annual_savings": monthly_cost * 0.8 * 12,
                "implementation": "Complex - income verification required",
                "confidence": "medium"
            })
            
        # Prescription discount program
        if monthly_cost > 20:
            discount_savings = min(monthly_cost * 0.25, 30)  # Up to $30 or 25%
            opportunities.append({
                "type": "PRESCRIPTION_DISCOUNT_PROGRAM",
                "description": "Use prescription discount card/program",
                "monthly_savings": discount_savings,
                "annual_savings": discount_savings * 12,
                "implementation": "Easy - immediate use",
                "confidence": "medium"
            })
            
        return opportunities
        
    def _categorize_cost(self, monthly_cost: float) -> str:
        """
        Categorize medication cost level
        """
        if monthly_cost <= 10:
            return "LOW"
        elif monthly_cost <= 30:
            return "MODERATE"
        elif monthly_cost <= 75:
            return "HIGH"
        else:
            return "VERY_HIGH"
            
    def _assess_affordability(self, monthly_cost: float) -> Dict[str, Any]:
        """
        Assess medication affordability
        """
        affordability_thresholds = {
            "excellent": 25,
            "good": 50,
            "moderate": 100,
            "challenging": 200
        }
        
        affordability_level = "very_challenging"
        for level, threshold in affordability_thresholds.items():
            if monthly_cost <= threshold:
                affordability_level = level
                break
                
        return {
            "level": affordability_level,
            "monthly_cost": monthly_cost,
            "annual_burden": monthly_cost * 12,
            "recommendation": self._get_affordability_recommendation(affordability_level, monthly_cost)
        }
        
    def _get_affordability_recommendation(self, level: str, cost: float) -> str:
        """
        Get affordability-based recommendation
        """
        recommendations = {
            "excellent": "Cost is very manageable with current insurance coverage",
            "good": "Reasonable cost - monitor for any changes in coverage",
            "moderate": "Consider generic alternatives or discount programs if available",
            "challenging": "Explore cost-saving options: generics, assistance programs, or alternatives",
            "very_challenging": "URGENT: Seek immediate cost-reduction strategies or alternative therapies"
        }
        
        return recommendations.get(level, "Consult healthcare provider about cost concerns")
        
    def _analyze_cost_distribution(self, individual_costs: Dict) -> Dict[str, Any]:
        """
        Analyze cost distribution across medication regimen
        """
        costs = [cost_info.get("monthly_cost", 0) for cost_info in individual_costs.values()]
        
        if not costs:
            return {"error": "No cost data available"}
            
        total_cost = sum(costs)
        highest_cost = max(costs)
        lowest_cost = min(costs)
        avg_cost = total_cost / len(costs)
        
        # Find most expensive medication
        most_expensive = max(individual_costs.items(), 
                           key=lambda x: x[1].get("monthly_cost", 0))
        
        return {
            "total_medications": len(costs),
            "total_monthly_cost": total_cost,
            "average_cost": avg_cost,
            "highest_cost": highest_cost,
            "lowest_cost": lowest_cost,
            "cost_range": highest_cost - lowest_cost,
            "most_expensive_medication": {
                "name": most_expensive[0],
                "cost": most_expensive[1].get("monthly_cost", 0),
                "percentage_of_total": (most_expensive[1].get("monthly_cost", 0) / total_cost * 100) if total_cost > 0 else 0
            }
        }
        
    def _calculate_optimization_score(self, individual_costs: Dict) -> float:
        """
        Calculate cost optimization score (0-100)
        """
        if not individual_costs:
            return 0.0
            
        total_savings_potential = sum(
            cost_info.get("generic_savings", 0) + 
            sum(opp.get("monthly_savings", 0) for opp in cost_info.get("savings_opportunities", []))
            for cost_info in individual_costs.values()
        )
        
        total_current_cost = sum(
            cost_info.get("monthly_cost", 0) for cost_info in individual_costs.values()
        )
        
        if total_current_cost == 0:
            return 100.0
            
        # Higher savings potential = lower optimization score
        savings_ratio = total_savings_potential / total_current_cost
        optimization_score = max(0, 100 - (savings_ratio * 100))
        
        return round(optimization_score, 1)
        
    def _assess_regimen_affordability(self, total_monthly: float) -> Dict[str, Any]:
        """
        Assess affordability of entire medication regimen
        """
        burden_levels = {
            "minimal": (0, 50),
            "light": (50, 150),
            "moderate": (150, 300),
            "heavy": (300, 500),
            "severe": (500, float('inf'))
        }
        
        burden_level = "severe"
        for level, (min_cost, max_cost) in burden_levels.items():
            if min_cost <= total_monthly < max_cost:
                burden_level = level
                break
                
        return {
            "burden_level": burden_level,
            "monthly_cost": total_monthly,
            "annual_cost": total_monthly * 12,
            "burden_category": self._get_burden_category_description(burden_level),
            "action_required": burden_level in ["heavy", "severe"]
        }
        
    def _get_burden_category_description(self, level: str) -> str:
        """
        Get description for burden category
        """
        descriptions = {
            "minimal": "Very manageable medication costs",
            "light": "Reasonable medication expenses", 
            "moderate": "Noticeable but manageable cost burden",
            "heavy": "Significant financial impact - optimization recommended",
            "severe": "Major financial burden - immediate intervention needed"
        }
        
        return descriptions.get(level, "Unknown burden level")
        
    def _generate_comparison_summary(self, original_cost: Dict, alternative_costs: List[Dict]) -> str:
        """
        Generate human-readable comparison summary
        """
        if not alternative_costs:
            return "No alternatives available for cost comparison"
            
        original_monthly = original_cost.get("monthly_cost", 0)
        best_alternative = alternative_costs[0]
        best_savings = best_alternative.get("potential_savings", 0)
        
        if best_savings > 10:
            return f"Best alternative could save ${best_savings:.2f}/month (${best_savings*12:.2f}/year)"
        elif best_savings > 0:
            return f"Modest savings available: ${best_savings:.2f}/month"
        else:
            return "Current medication appears cost-optimal among available alternatives"
            
    def _estimate_medication_pricing(self, medication: str) -> Dict[str, Any]:
        """
        Estimate pricing for unknown medications
        """
        # Base estimation on medication type patterns
        base_price = 50.0  # Default base price
        
        # Adjust based on medication name patterns
        if any(term in medication for term in ["generic", "basic", "standard"]):
            base_price = 25.0
        elif any(term in medication for term in ["brand", "specialty", "advanced"]):
            base_price = 150.0
        elif any(term in medication for term in ["injection", "infusion", "biologic"]):
            base_price = 500.0
            
        return {
            "retail_price": base_price,
            "wholesale_price": base_price * 0.7,
            "confidence": "low",
            "estimation_method": "pattern_based",
            "note": "Estimated pricing - actual costs may vary significantly"
        }
        
    def _get_error_cost_template(self, medication: str, error_message: str) -> Dict[str, Any]:
        """
        Return error template for cost calculation failures
        """
        return {
            "medication": medication,
            "monthly_cost": 0.0,
            "copay": 0.0,
            "deductible_impact": 0.0,
            "retail_price": 0.0,
            "error": error_message,
            "calculation_status": "failed",
            "recommendations": ["Unable to calculate costs - consult pharmacy for pricing"]
        }
        
    def _get_timestamp(self) -> str:
        """
        Get current timestamp
        """
        from datetime import datetime
        return datetime.now().isoformat()
        
    def _initialize_cost_database(self) -> Dict[str, Dict[str, Any]]:
        """
        Initialize comprehensive medication cost database
        """
        return {
            # Statins
            "atorvastatin": {
                "retail_price": 45.00,
                "wholesale_price": 35.00,
                "generic_available": True,
                "brand_name": "Lipitor",
                "therapeutic_class": "statin"
            },
            "simvastatin": {
                "retail_price": 25.00,
                "wholesale_price": 18.00,
                "generic_available": True,
                "brand_name": "Zocor",
                "therapeutic_class": "statin"
            },
            "rosuvastatin": {
                "retail_price": 85.00,
                "wholesale_price": 65.00,
                "generic_available": True,
                "brand_name": "Crestor",
                "therapeutic_class": "statin"
            },
            "pravastatin": {
                "retail_price": 30.00,
                "wholesale_price": 22.00,
                "generic_available": True,
                "brand_name": "Pravachol",
                "therapeutic_class": "statin"
            },
            
            # Anticoagulants
            "warfarin": {
                "retail_price": 15.00,
                "wholesale_price": 10.00,
                "generic_available": True,
                "brand_name": "Coumadin",
                "therapeutic_class": "anticoagulant"
            },
            "apixaban": {
                "retail_price": 485.00,
                "wholesale_price": 425.00,
                "generic_available": False,
                "brand_name": "Eliquis",
                "therapeutic_class": "anticoagulant"
            },
            "rivaroxaban": {
                "retail_price": 475.00,
                "wholesale_price": 415.00,
                "generic_available": False,
                "brand_name": "Xarelto",
                "therapeutic_class": "anticoagulant"
            },
            
            # Diabetes medications
            "metformin": {
                "retail_price": 12.00,
                "wholesale_price": 8.00,
                "generic_available": True,
                "brand_name": "Glucophage",
                "therapeutic_class": "diabetes"
            },
            "sitagliptin": {
                "retail_price": 425.00,
                "wholesale_price": 375.00,
                "generic_available": False,
                "brand_name": "Januvia",
                "therapeutic_class": "diabetes"
            },
            "empagliflozin": {
                "retail_price": 565.00,
                "wholesale_price": 495.00,
                "generic_available": False,
                "brand_name": "Jardiance",
                "therapeutic_class": "diabetes"
            },
            
            # ACE Inhibitors
            "lisinopril": {
                "retail_price": 18.00,
                "wholesale_price": 12.00,
                "generic_available": True,
                "brand_name": "Prinivil",
                "therapeutic_class": "ace_inhibitor"
            },
            
            # Diuretics
            "furosemide": {
                "retail_price": 10.00,
                "wholesale_price": 6.00,
                "generic_available": True,
                "brand_name": "Lasix",
                "therapeutic_class": "diuretic"
            },
            "hydrochlorothiazide": {
                "retail_price": 8.00,
                "wholesale_price": 5.00,
                "generic_available": True,
                "brand_name": "Microzide",
                "therapeutic_class": "diuretic"
            },
            
            # Cardiac medications
            "digoxin": {
                "retail_price": 22.00,
                "wholesale_price": 15.00,
                "generic_available": True,
                "brand_name": "Lanoxin",
                "therapeutic_class": "cardiac_glycoside"
            },
            "amiodarone": {
                "retail_price": 65.00,
                "wholesale_price": 45.00,
                "generic_available": True,
                "brand_name": "Cordarone",
                "therapeutic_class": "antiarrhythmic"
            },
            
            # Pain medications
            "aspirin": {
                "retail_price": 5.00,
                "wholesale_price": 3.00,
                "generic_available": True,
                "brand_name": "Bayer Aspirin",
                "therapeutic_class": "nsaid"
            },
            "ibuprofen": {
                "retail_price": 8.00,
                "wholesale_price": 5.00,
                "generic_available": True,
                "brand_name": "Advil",
                "therapeutic_class": "nsaid"
            }
        }
        
    def _initialize_insurance_tiers(self) -> Dict[str, Dict[str, Any]]:
        """
        Initialize insurance tier copay structure
        """
        return {
            "tier 1": {
                "copay_type": "fixed",
                "copay_amount": 10.00,
                "description": "Preferred generic",
                "coverage_level": "excellent"
            },
            "tier 2": {
                "copay_type": "fixed", 
                "copay_amount": 30.00,
                "description": "Generic",
                "coverage_level": "good"
            },
            "tier 3": {
                "copay_type": "fixed",
                "copay_amount": 60.00,
                "description": "Preferred brand",
                "coverage_level": "moderate"
            },
            "tier 4": {
                "copay_type": "percentage",
                "copay_amount": 25.0,  # 25%
                "max_copay": 150.00,
                "description": "Non-preferred brand",
                "coverage_level": "limited"
            },
            "tier 5": {
                "copay_type": "percentage",
                "copay_amount": 40.0,  # 40%
                "max_copay": 300.00,
                "description": "Specialty",
                "coverage_level": "minimal"
            },
            "not_covered": {
                "copay_type": "percentage",
                "copay_amount": 100.0,  # 100%
                "description": "Not covered",
                "coverage_level": "none"
            }
        }
        
    def _initialize_generic_pricing(self) -> Dict[str, Dict[str, Any]]:
        """
        Initialize generic medication pricing
        """
        return {
            "atorvastatin": {
                "generic_name": "atorvastatin calcium",
                "generic_price": 15.00,
                "brand_price": 45.00
            },
            "simvastatin": {
                "generic_name": "simvastatin",
                "generic_price": 10.00,
                "brand_price": 25.00
            },
            "rosuvastatin": {
                "generic_name": "rosuvastatin calcium",
                "generic_price": 35.00,
                "brand_price": 85.00
            },
            "pravastatin": {
                "generic_name": "pravastatin sodium",
                "generic_price": 12.00,
                "brand_price": 30.00
            },
            "warfarin": {
                "generic_name": "warfarin sodium",
                "generic_price": 8.00,
                "brand_price": 15.00
            },
            "metformin": {
                "generic_name": "metformin hydrochloride",
                "generic_price": 6.00,
                "brand_price": 12.00
            },
            "lisinopril": {
                "generic_name": "lisinopril",
                "generic_price": 8.00,
                "brand_price": 18.00
            },
            "furosemide": {
                "generic_name": "furosemide",
                "generic_price": 4.00,
                "brand_price": 10.00
            },
            "hydrochlorothiazide": {
                "generic_name": "hydrochlorothiazide",
                "generic_price": 3.00,
                "brand_price": 8.00
            },
            "digoxin": {
                "generic_name": "digoxin",
                "generic_price": 10.00,
                "brand_price": 22.00
            },
            "amiodarone": {
                "generic_name": "amiodarone hydrochloride",
                "generic_price": 25.00,
                "brand_price": 65.00
            }
        }
