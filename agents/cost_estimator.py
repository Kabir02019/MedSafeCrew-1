"""
Cost Estimator Agent - Calculates medication costs and financial impact
"""

import logging
from typing import List, Dict, Any
from crewai import Agent
from tools.cost_calculator import CostCalculatorTool
from utils.memory import MemoryManager

logger = logging.getLogger(__name__)

class CostEstimatorAgent:
    """
    Agent specialized in calculating medication costs and financial impact analysis
    """
    
    def __init__(self):
        self.memory_manager = MemoryManager()
        self.cost_calculator_tool = CostCalculatorTool()
        self.setup_agent()
        
    def setup_agent(self):
        """Initialize the cost estimator agent"""
        self.agent = Agent(
            role="Medication Cost Analyst",
            goal="Calculate comprehensive medication costs, analyze financial impact, and identify cost-saving opportunities for patients",
            backstory="""You are a healthcare economics specialist with expertise in medication 
            pricing, insurance cost-sharing, and pharmaceutical economics. Your role is to provide 
            accurate cost estimates, identify cost-saving opportunities, and help patients understand 
            the financial implications of their medication regimens. You understand copay structures, 
            deductibles, coverage gaps, and generic alternatives.""",
            tools=[self.cost_calculator_tool],
            verbose=True,
            memory=True
        )
        
    def estimate_costs(self, session_id: str) -> Dict[str, Any]:
        """
        Estimate comprehensive medication costs and financial impact
        
        Args:
            session_id: Session identifier for memory management
            
        Returns:
            Comprehensive cost analysis and financial impact assessment
        """
        try:
            logger.info("Starting comprehensive medication cost analysis")
            
            # Get previous analysis results from memory
            input_data = self.memory_manager.get_context(session_id, "input")
            recommendations_data = self.memory_manager.get_context(session_id, "alternative_recommendations")
            coverage_data = self.memory_manager.get_context(session_id, "insurance_coverage")
            
            if not input_data:
                raise ValueError("Patient input data not found in memory")
                
            original_medications = input_data.get("medications", [])
            recommendations = recommendations_data.get("recommendations", []) if recommendations_data else []
            coverage_info = coverage_data if coverage_data else {}
            
            # Calculate costs for original medications
            original_costs = self.calculate_original_medication_costs(original_medications, coverage_info)
            
            # Calculate costs for recommended alternatives
            alternatives_costs = self.calculate_alternatives_costs(recommendations, coverage_info)
            
            # Perform cost comparison analysis
            cost_comparison = self.perform_cost_comparison_analysis(original_costs, alternatives_costs)
            
            # Calculate annual cost projections
            annual_projections = self.calculate_annual_cost_projections(original_costs, alternatives_costs)
            
            # Identify cost-saving opportunities
            cost_savings_opportunities = self.identify_cost_saving_opportunities(
                original_costs, alternatives_costs, coverage_info
            )
            
            # Generate financial impact assessment
            financial_impact = self.assess_financial_impact(cost_comparison, annual_projections, cost_savings_opportunities)
            
            # Compile cost analysis report
            cost_report = {
                "original_medications_costs": original_costs,
                "alternatives_costs": alternatives_costs,
                "cost_comparison": cost_comparison,
                "annual_projections": annual_projections,
                "cost_savings_opportunities": cost_savings_opportunities,
                "financial_impact_assessment": financial_impact,
                "monthly_cost_summary": self.generate_monthly_cost_summary(original_costs, alternatives_costs),
                "cost_optimization_score": self.calculate_cost_optimization_score(cost_comparison),
                "timestamp": self.memory_manager.get_timestamp()
            }
            
            # Store cost analysis in memory
            self.memory_manager.store_context(session_id, "cost_estimation", cost_report)
            
            logger.info("Medication cost analysis completed successfully")
            return cost_report
            
        except Exception as e:
            logger.error(f"Error in medication cost analysis: {str(e)}")
            error_result = {
                "error": str(e),
                "cost_analysis_status": "failed"
            }
            self.memory_manager.store_context(session_id, "cost_estimation_error", error_result)
            return error_result
            
    def calculate_original_medication_costs(self, medications: List[str], coverage_info: Dict) -> Dict[str, Any]:
        """
        Calculate costs for original medications
        """
        medication_costs = {}
        total_monthly_cost = 0.0
        
        original_coverage = coverage_info.get("original_medications_coverage", {})
        
        for medication in medications:
            try:
                # Get cost information using the cost calculator tool
                cost_info = self.cost_calculator_tool.calculate_medication_cost(
                    medication, 
                    coverage_info=original_coverage.get(medication, {})
                )
                
                medication_costs[medication] = {
                    "monthly_cost": cost_info.get("monthly_cost", 0.0),
                    "copay": cost_info.get("copay", 0.0),
                    "deductible_impact": cost_info.get("deductible_impact", 0.0),
                    "formulary_tier": cost_info.get("formulary_tier", "Unknown"),
                    "generic_available": cost_info.get("generic_available", False),
                    "brand_vs_generic_savings": cost_info.get("generic_savings", 0.0),
                    "retail_price": cost_info.get("retail_price", 0.0),
                    "insurance_coverage_percentage": cost_info.get("coverage_percentage", 0.0)
                }
                
                total_monthly_cost += cost_info.get("monthly_cost", 0.0)
                
            except Exception as e:
                logger.warning(f"Error calculating cost for {medication}: {str(e)}")
                medication_costs[medication] = {
                    "monthly_cost": 0.0,
                    "copay": 0.0,
                    "error": str(e),
                    "cost_status": "calculation_failed"
                }
                
        return {
            "individual_costs": medication_costs,
            "total_monthly_cost": total_monthly_cost,
            "cost_breakdown": self.breakdown_cost_components(medication_costs),
            "high_cost_medications": self.identify_high_cost_medications(medication_costs)
        }
        
    def calculate_alternatives_costs(self, recommendations: List[Dict], coverage_info: Dict) -> Dict[str, Any]:
        """
        Calculate costs for recommended alternatives
        """
        alternatives_costs = {}
        alternatives_coverage = coverage_info.get("alternatives_coverage", {})
        
        for recommendation in recommendations:
            original_med = recommendation.get("original_medication")
            alternatives = recommendation.get("alternatives", [])
            
            alternative_cost_analysis = []
            
            for alternative in alternatives:
                alt_name = alternative.get("name")
                try:
                    # Get coverage info for this alternative
                    alt_coverage_list = alternatives_coverage.get(original_med, [])
                    alt_coverage_info = next(
                        (alt for alt in alt_coverage_list if alt.get("name") == alt_name), 
                        {}
                    )
                    
                    # Calculate cost for alternative
                    cost_info = self.cost_calculator_tool.calculate_medication_cost(
                        alt_name,
                        coverage_info=alt_coverage_info
                    )
                    
                    alternative_cost_data = {
                        "name": alt_name,
                        "monthly_cost": cost_info.get("monthly_cost", 0.0),
                        "copay": cost_info.get("copay", 0.0),
                        "deductible_impact": cost_info.get("deductible_impact", 0.0),
                        "formulary_tier": cost_info.get("formulary_tier", "Unknown"),
                        "cost_advantage": self.calculate_cost_advantage(cost_info),
                        "potential_savings": cost_info.get("potential_savings", 0.0)
                    }
                    
                    alternative_cost_analysis.append(alternative_cost_data)
                    
                except Exception as e:
                    logger.warning(f"Error calculating cost for alternative {alt_name}: {str(e)}")
                    alternative_cost_analysis.append({
                        "name": alt_name,
                        "monthly_cost": 0.0,
                        "error": str(e),
                        "cost_status": "calculation_failed"
                    })
                    
            # Sort alternatives by cost advantage (lowest cost first)
            alternative_cost_analysis.sort(key=lambda x: x.get("monthly_cost", float('inf')))
            alternatives_costs[original_med] = alternative_cost_analysis
            
        return alternatives_costs
        
    def perform_cost_comparison_analysis(self, original_costs: Dict, alternatives_costs: Dict) -> Dict[str, Any]:
        """
        Perform comprehensive cost comparison analysis
        """
        comparison_analysis = {
            "medication_comparisons": [],
            "total_potential_savings": 0.0,
            "percentage_savings": 0.0,
            "cost_impact_summary": {},
            "best_cost_alternatives": {}
        }
        
        original_total = original_costs.get("total_monthly_cost", 0.0)
        potential_new_total = 0.0
        
        # Compare each medication with its alternatives
        for original_med, original_cost_data in original_costs.get("individual_costs", {}).items():
            original_monthly_cost = original_cost_data.get("monthly_cost", 0.0)
            
            if original_med in alternatives_costs:
                alternatives = alternatives_costs[original_med]
                
                if alternatives:
                    # Find the most cost-effective alternative
                    best_alternative = min(alternatives, key=lambda x: x.get("monthly_cost", float('inf')))
                    best_alt_cost = best_alternative.get("monthly_cost", 0.0)
                    
                    savings = original_monthly_cost - best_alt_cost
                    percentage_savings = (savings / original_monthly_cost * 100) if original_monthly_cost > 0 else 0
                    
                    comparison_analysis["medication_comparisons"].append({
                        "original_medication": original_med,
                        "original_monthly_cost": original_monthly_cost,
                        "best_alternative": best_alternative["name"],
                        "alternative_monthly_cost": best_alt_cost,
                        "monthly_savings": savings,
                        "percentage_savings": percentage_savings,
                        "recommendation": "Switch" if savings > 5 else "Consider",
                        "cost_effectiveness": "High" if percentage_savings > 25 else "Moderate" if percentage_savings > 10 else "Low"
                    })
                    
                    comparison_analysis["best_cost_alternatives"][original_med] = best_alternative
                    comparison_analysis["total_potential_savings"] += max(0, savings)
                    potential_new_total += min(original_monthly_cost, best_alt_cost)
                else:
                    potential_new_total += original_monthly_cost
            else:
                potential_new_total += original_monthly_cost
                
        # Calculate overall savings percentage
        if original_total > 0:
            comparison_analysis["percentage_savings"] = (comparison_analysis["total_potential_savings"] / original_total) * 100
            
        comparison_analysis["cost_impact_summary"] = {
            "current_monthly_total": original_total,
            "optimized_monthly_total": potential_new_total,
            "monthly_savings": comparison_analysis["total_potential_savings"],
            "annual_savings": comparison_analysis["total_potential_savings"] * 12
        }
        
        return comparison_analysis
        
    def calculate_annual_cost_projections(self, original_costs: Dict, alternatives_costs: Dict) -> Dict[str, Any]:
        """
        Calculate annual cost projections and trends
        """
        original_monthly = original_costs.get("total_monthly_cost", 0.0)
        
        # Calculate best-case scenario with all cost-effective alternatives
        optimized_monthly = 0.0
        for original_med, original_cost_data in original_costs.get("individual_costs", {}).items():
            original_med_cost = original_cost_data.get("monthly_cost", 0.0)
            
            if original_med in alternatives_costs and alternatives_costs[original_med]:
                # Use the lowest cost alternative
                best_alt_cost = min(alt.get("monthly_cost", float('inf')) for alt in alternatives_costs[original_med])
                optimized_monthly += min(original_med_cost, best_alt_cost)
            else:
                optimized_monthly += original_med_cost
                
        projections = {
            "current_scenario": {
                "monthly_cost": original_monthly,
                "annual_cost": original_monthly * 12,
                "quarterly_cost": original_monthly * 3
            },
            "optimized_scenario": {
                "monthly_cost": optimized_monthly,
                "annual_cost": optimized_monthly * 12,
                "quarterly_cost": optimized_monthly * 3
            },
            "savings_projections": {
                "monthly_savings": original_monthly - optimized_monthly,
                "annual_savings": (original_monthly - optimized_monthly) * 12,
                "five_year_savings": (original_monthly - optimized_monthly) * 12 * 5
            },
            "cost_trends": {
                "inflation_adjustment": original_monthly * 0.03,  # 3% annual healthcare inflation
                "projected_annual_increase": original_monthly * 12 * 0.03
            }
        }
        
        return projections
        
    def identify_cost_saving_opportunities(self, original_costs: Dict, alternatives_costs: Dict, 
                                        coverage_info: Dict) -> List[Dict[str, Any]]:
        """
        Identify specific cost-saving opportunities
        """
        opportunities = []
        
        # Generic substitution opportunities
        for med, cost_data in original_costs.get("individual_costs", {}).items():
            if cost_data.get("generic_available", False):
                generic_savings = cost_data.get("brand_vs_generic_savings", 0.0)
                if generic_savings > 10:  # Significant savings threshold
                    opportunities.append({
                        "type": "GENERIC_SUBSTITUTION",
                        "medication": med,
                        "opportunity": f"Switch to generic version",
                        "monthly_savings": generic_savings,
                        "annual_savings": generic_savings * 12,
                        "ease_of_implementation": "High",
                        "priority": "HIGH" if generic_savings > 50 else "MODERATE"
                    })
                    
        # Formulary optimization opportunities
        formulary_analysis = coverage_info.get("formulary_analysis", {})
        for opportunity in formulary_analysis.get("coverage_optimization_opportunities", []):
            opportunities.append({
                "type": "FORMULARY_OPTIMIZATION",
                "medication": opportunity["original_medication"],
                "opportunity": f"Switch to preferred formulary alternative",
                "description": f"Move from {opportunity['original_tier']} to {opportunity['alternative_tier']}",
                "potential_savings": opportunity["potential_savings"],
                "ease_of_implementation": "Moderate",
                "priority": "MODERATE"
            })
            
        # Mail-order pharmacy opportunities
        high_cost_meds = original_costs.get("high_cost_medications", [])
        for med in high_cost_meds:
            opportunities.append({
                "type": "MAIL_ORDER_PHARMACY",
                "medication": med,
                "opportunity": "Use mail-order pharmacy for 90-day supply",
                "monthly_savings": 15,  # Estimated savings
                "annual_savings": 180,
                "ease_of_implementation": "High",
                "priority": "LOW"
            })
            
        # Patient assistance program opportunities
        for med, cost_data in original_costs.get("individual_costs", {}).items():
            monthly_cost = cost_data.get("monthly_cost", 0.0)
            if monthly_cost > 100:  # High-cost threshold
                opportunities.append({
                    "type": "PATIENT_ASSISTANCE_PROGRAM",
                    "medication": med,
                    "opportunity": "Apply for manufacturer patient assistance program",
                    "potential_savings": "Up to 100% of cost",
                    "ease_of_implementation": "Moderate",
                    "priority": "HIGH",
                    "requirements": "Income verification may be required"
                })
                
        # Sort opportunities by potential impact
        opportunities.sort(key=lambda x: x.get("monthly_savings", 0), reverse=True)
        
        return opportunities
        
    def assess_financial_impact(self, cost_comparison: Dict, annual_projections: Dict, 
                              cost_savings_opportunities: List[Dict]) -> Dict[str, Any]:
        """
        Assess overall financial impact and provide recommendations
        """
        current_annual = annual_projections["current_scenario"]["annual_cost"]
        optimized_annual = annual_projections["optimized_scenario"]["annual_cost"]
        annual_savings = annual_projections["savings_projections"]["annual_savings"]
        
        # Categorize financial impact
        impact_level = "LOW"
        if annual_savings > 1000:
            impact_level = "HIGH"
        elif annual_savings > 300:
            impact_level = "MODERATE"
            
        # Calculate affordability metrics
        affordability_assessment = {
            "current_burden": self.categorize_cost_burden(current_annual),
            "optimized_burden": self.categorize_cost_burden(optimized_annual),
            "improvement_potential": impact_level
        }
        
        # Priority recommendations
        priority_recommendations = []
        
        if annual_savings > 500:
            priority_recommendations.append({
                "action": "Implement cost-optimization plan",
                "urgency": "HIGH",
                "expected_outcome": f"Save ${annual_savings:.0f} annually"
            })
            
        if len(cost_savings_opportunities) > 3:
            priority_recommendations.append({
                "action": "Review with pharmacist for optimization",
                "urgency": "MODERATE",
                "expected_outcome": "Identify additional savings opportunities"
            })
            
        high_priority_opportunities = [opp for opp in cost_savings_opportunities if opp.get("priority") == "HIGH"]
        if high_priority_opportunities:
            priority_recommendations.append({
                "action": f"Focus on {len(high_priority_opportunities)} high-priority cost-saving opportunities",
                "urgency": "HIGH",
                "expected_outcome": "Maximum cost reduction impact"
            })
            
        return {
            "financial_impact_level": impact_level,
            "affordability_assessment": affordability_assessment,
            "cost_burden_analysis": {
                "current_monthly_burden": current_annual / 12,
                "optimized_monthly_burden": optimized_annual / 12,
                "burden_reduction": (current_annual - optimized_annual) / 12
            },
            "priority_recommendations": priority_recommendations,
            "long_term_outlook": {
                "five_year_savings": annual_savings * 5,
                "inflation_adjusted_savings": annual_savings * 5 * 0.97  # Account for inflation
            }
        }
        
    def generate_monthly_cost_summary(self, original_costs: Dict, alternatives_costs: Dict) -> Dict[str, Any]:
        """
        Generate a clear monthly cost summary
        """
        original_total = original_costs.get("total_monthly_cost", 0.0)
        
        # Calculate optimized total
        optimized_total = 0.0
        for med, cost_data in original_costs.get("individual_costs", {}).items():
            original_med_cost = cost_data.get("monthly_cost", 0.0)
            
            if med in alternatives_costs and alternatives_costs[med]:
                best_alt_cost = min(alt.get("monthly_cost", float('inf')) for alt in alternatives_costs[med])
                optimized_total += min(original_med_cost, best_alt_cost)
            else:
                optimized_total += original_med_cost
                
        return {
            "current_monthly_total": original_total,
            "optimized_monthly_total": optimized_total,
            "potential_monthly_savings": original_total - optimized_total,
            "savings_percentage": ((original_total - optimized_total) / original_total * 100) if original_total > 0 else 0,
            "cost_categories": {
                "high_cost": len([m for m, c in original_costs.get("individual_costs", {}).items() 
                                if c.get("monthly_cost", 0) > 100]),
                "moderate_cost": len([m for m, c in original_costs.get("individual_costs", {}).items() 
                                    if 25 <= c.get("monthly_cost", 0) <= 100]),
                "low_cost": len([m for m, c in original_costs.get("individual_costs", {}).items() 
                               if c.get("monthly_cost", 0) < 25])
            }
        }
        
    def calculate_cost_optimization_score(self, cost_comparison: Dict) -> float:
        """
        Calculate cost optimization score (0-100)
        """
        total_savings = cost_comparison.get("total_potential_savings", 0.0)
        percentage_savings = cost_comparison.get("percentage_savings", 0.0)
        
        # Base score from percentage savings
        base_score = min(percentage_savings * 2, 60)  # Max 60 points from percentage
        
        # Bonus points for absolute savings
        if total_savings > 100:
            base_score += 20
        elif total_savings > 50:
            base_score += 15
        elif total_savings > 25:
            base_score += 10
        elif total_savings > 10:
            base_score += 5
            
        # Bonus for number of optimization opportunities
        num_comparisons = len(cost_comparison.get("medication_comparisons", []))
        if num_comparisons > 3:
            base_score += 10
        elif num_comparisons > 1:
            base_score += 5
            
        return min(100.0, base_score)
        
    def breakdown_cost_components(self, medication_costs: Dict) -> Dict[str, float]:
        """
        Break down cost components across all medications
        """
        total_copays = sum(med.get("copay", 0.0) for med in medication_costs.values())
        total_deductible = sum(med.get("deductible_impact", 0.0) for med in medication_costs.values())
        total_retail = sum(med.get("retail_price", 0.0) for med in medication_costs.values())
        
        return {
            "total_copays": total_copays,
            "total_deductible_impact": total_deductible,
            "total_retail_value": total_retail,
            "insurance_savings": total_retail - total_copays - total_deductible
        }
        
    def identify_high_cost_medications(self, medication_costs: Dict) -> List[str]:
        """
        Identify medications with high monthly costs
        """
        high_cost_threshold = 75  # $75/month threshold
        return [med for med, cost_data in medication_costs.items() 
                if cost_data.get("monthly_cost", 0.0) > high_cost_threshold]
        
    def calculate_cost_advantage(self, cost_info: Dict) -> float:
        """
        Calculate cost advantage score for ranking alternatives
        """
        monthly_cost = cost_info.get("monthly_cost", 0.0)
        
        # Lower cost = higher advantage
        if monthly_cost <= 10:
            return 100.0
        elif monthly_cost <= 25:
            return 80.0
        elif monthly_cost <= 50:
            return 60.0
        elif monthly_cost <= 100:
            return 40.0
        else:
            return 20.0
            
    def categorize_cost_burden(self, annual_cost: float) -> str:
        """
        Categorize the cost burden level
        """
        if annual_cost <= 500:
            return "LOW"
        elif annual_cost <= 1500:
            return "MODERATE"
        elif annual_cost <= 3000:
            return "HIGH"
        else:
            return "VERY_HIGH"
