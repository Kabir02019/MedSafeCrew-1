"""
Coverage Checker Agent - Validates insurance coverage and formulary status
"""

import logging
from typing import List, Dict, Any
from crewai import Agent
from tools.formulary_lookup import FormularyLookupTool
from utils.memory import MemoryManager

logger = logging.getLogger(__name__)

class CoverageCheckerAgent:
    """
    Agent specialized in checking insurance coverage and formulary status
    """
    
    def __init__(self):
        self.memory_manager = MemoryManager()
        self.formulary_lookup_tool = FormularyLookupTool()
        self.setup_agent()
        
    def setup_agent(self):
        """Initialize the coverage checker agent"""
        self.agent = Agent(
            role="Insurance Coverage Specialist",
            goal="Verify insurance coverage, formulary status, and prior authorization requirements for all medications and alternatives",
            backstory="""You are an insurance and pharmacy benefits specialist with extensive 
            knowledge of formulary management, prior authorization processes, and insurance 
            coverage policies. Your expertise helps patients and providers navigate complex 
            insurance requirements to ensure medications are covered and accessible. You 
            understand step therapy protocols, formulary tiers, and cost-sharing structures.""",
            tools=[self.formulary_lookup_tool],
            verbose=True,
            memory=True
        )
        
    def check_coverage(self, session_id: str) -> Dict[str, Any]:
        """
        Check insurance coverage for all medications and alternatives
        
        Args:
            session_id: Session identifier for memory management
            
        Returns:
            Comprehensive insurance coverage analysis
        """
        try:
            logger.info("Starting insurance coverage analysis")
            
            # Get previous analysis results from memory
            input_data = self.memory_manager.get_context(session_id, "input")
            recommendations_data = self.memory_manager.get_context(session_id, "alternative_recommendations")
            safety_data = self.memory_manager.get_context(session_id, "patient_safety")
            
            if not input_data:
                raise ValueError("Patient input data not found in memory")
                
            original_medications = input_data.get("medications", [])
            recommendations = recommendations_data.get("recommendations", []) if recommendations_data else []
            
            # Check coverage for original medications
            original_coverage = self.check_medications_coverage(original_medications)
            
            # Check coverage for recommended alternatives
            alternatives_coverage = self.check_alternatives_coverage(recommendations)
            
            # Analyze formulary preferences and restrictions
            formulary_analysis = self.analyze_formulary_preferences(original_coverage, alternatives_coverage)
            
            # Check prior authorization requirements
            prior_auth_analysis = self.analyze_prior_authorization_requirements(
                original_medications, recommendations
            )
            
            # Generate coverage optimization recommendations
            coverage_optimization = self.generate_coverage_optimization_recommendations(
                original_coverage, alternatives_coverage, formulary_analysis, prior_auth_analysis
            )
            
            # Compile coverage report
            coverage_report = {
                "original_medications_coverage": original_coverage,
                "alternatives_coverage": alternatives_coverage,
                "formulary_analysis": formulary_analysis,
                "prior_authorization": prior_auth_analysis,
                "coverage_optimization": coverage_optimization,
                "overall_coverage_score": self.calculate_coverage_score(original_coverage, alternatives_coverage),
                "potential_coverage_issues": self.identify_coverage_issues(original_coverage, alternatives_coverage),
                "timestamp": self.memory_manager.get_timestamp()
            }
            
            # Store coverage analysis in memory
            self.memory_manager.store_context(session_id, "insurance_coverage", coverage_report)
            
            logger.info("Insurance coverage analysis completed successfully")
            return coverage_report
            
        except Exception as e:
            logger.error(f"Error in insurance coverage analysis: {str(e)}")
            error_result = {
                "error": str(e),
                "coverage_analysis_status": "failed"
            }
            self.memory_manager.store_context(session_id, "insurance_coverage_error", error_result)
            return error_result
            
    def check_medications_coverage(self, medications: List[str]) -> Dict[str, Any]:
        """
        Check coverage status for original medications
        """
        coverage_results = {}
        
        for medication in medications:
            try:
                # Use formulary lookup tool to check coverage
                coverage_info = self.formulary_lookup_tool.check_formulary_coverage(medication)
                
                coverage_results[medication] = {
                    "covered": coverage_info.get("is_covered", False),
                    "formulary_tier": coverage_info.get("tier", "Not Listed"),
                    "copay_estimate": coverage_info.get("copay", "Unknown"),
                    "requires_prior_auth": coverage_info.get("prior_auth_required", False),
                    "step_therapy_required": coverage_info.get("step_therapy", False),
                    "quantity_limits": coverage_info.get("quantity_limits", None),
                    "coverage_restrictions": coverage_info.get("restrictions", []),
                    "preferred_alternatives": coverage_info.get("preferred_alternatives", [])
                }
                
            except Exception as e:
                logger.warning(f"Error checking coverage for {medication}: {str(e)}")
                coverage_results[medication] = {
                    "covered": False,
                    "formulary_tier": "Error",
                    "copay_estimate": "Unable to determine",
                    "requires_prior_auth": True,  # Conservative assumption
                    "error": str(e)
                }
                
        return coverage_results
        
    def check_alternatives_coverage(self, recommendations: List[Dict]) -> Dict[str, Any]:
        """
        Check coverage status for recommended alternatives
        """
        alternatives_coverage = {}
        
        for recommendation in recommendations:
            original_med = recommendation.get("original_medication")
            alternatives = recommendation.get("alternatives", [])
            
            alt_coverage_info = []
            
            for alternative in alternatives:
                alt_name = alternative.get("name")
                try:
                    # Check coverage for this alternative
                    coverage_info = self.formulary_lookup_tool.check_formulary_coverage(alt_name)
                    
                    alt_coverage = {
                        "name": alt_name,
                        "covered": coverage_info.get("is_covered", False),
                        "formulary_tier": coverage_info.get("tier", "Not Listed"),
                        "copay_estimate": coverage_info.get("copay", "Unknown"),
                        "requires_prior_auth": coverage_info.get("prior_auth_required", False),
                        "step_therapy_required": coverage_info.get("step_therapy", False),
                        "coverage_advantage": self.calculate_coverage_advantage(coverage_info),
                        "cost_comparison": "Better" if coverage_info.get("tier", 5) < 3 else "Similar"
                    }
                    
                    alt_coverage_info.append(alt_coverage)
                    
                except Exception as e:
                    logger.warning(f"Error checking coverage for alternative {alt_name}: {str(e)}")
                    alt_coverage_info.append({
                        "name": alt_name,
                        "covered": False,
                        "formulary_tier": "Error",
                        "error": str(e)
                    })
                    
            # Sort alternatives by coverage advantage
            alt_coverage_info.sort(key=lambda x: x.get("coverage_advantage", 0), reverse=True)
            alternatives_coverage[original_med] = alt_coverage_info
            
        return alternatives_coverage
        
    def analyze_formulary_preferences(self, original_coverage: Dict, alternatives_coverage: Dict) -> Dict[str, Any]:
        """
        Analyze formulary preferences and identify optimization opportunities
        """
        analysis = {
            "preferred_medications": [],
            "non_preferred_medications": [],
            "tier_distribution": {"tier_1": 0, "tier_2": 0, "tier_3": 0, "tier_4": 0, "not_covered": 0},
            "coverage_optimization_opportunities": [],
            "formulary_compliance_score": 0.0
        }
        
        # Analyze original medications
        total_meds = 0
        preferred_count = 0
        
        for med, coverage in original_coverage.items():
            total_meds += 1
            tier = coverage.get("formulary_tier", "Not Listed")
            
            if tier in ["Tier 1", "Tier 2"]:
                analysis["preferred_medications"].append({
                    "medication": med,
                    "tier": tier,
                    "status": "Formulary preferred"
                })
                preferred_count += 1
            else:
                analysis["non_preferred_medications"].append({
                    "medication": med,
                    "tier": tier,
                    "status": "Non-preferred or not covered"
                })
                
            # Update tier distribution
            if "tier 1" in tier.lower():
                analysis["tier_distribution"]["tier_1"] += 1
            elif "tier 2" in tier.lower():
                analysis["tier_distribution"]["tier_2"] += 1
            elif "tier 3" in tier.lower():
                analysis["tier_distribution"]["tier_3"] += 1
            elif "tier 4" in tier.lower():
                analysis["tier_distribution"]["tier_4"] += 1
            else:
                analysis["tier_distribution"]["not_covered"] += 1
                
        # Identify optimization opportunities
        for original_med, alternatives in alternatives_coverage.items():
            original_tier = original_coverage.get(original_med, {}).get("formulary_tier", "Not Listed")
            
            for alt in alternatives:
                alt_tier = alt.get("formulary_tier", "Not Listed")
                if self.is_better_tier(alt_tier, original_tier):
                    analysis["coverage_optimization_opportunities"].append({
                        "original_medication": original_med,
                        "original_tier": original_tier,
                        "alternative_medication": alt["name"],
                        "alternative_tier": alt_tier,
                        "potential_savings": self.estimate_tier_savings(original_tier, alt_tier)
                    })
                    
        # Calculate formulary compliance score
        if total_meds > 0:
            analysis["formulary_compliance_score"] = (preferred_count / total_meds) * 100
            
        return analysis
        
    def analyze_prior_authorization_requirements(self, original_medications: List[str], 
                                               recommendations: List[Dict]) -> Dict[str, Any]:
        """
        Analyze prior authorization requirements for all medications
        """
        prior_auth_analysis = {
            "medications_requiring_prior_auth": [],
            "alternatives_requiring_prior_auth": [],
            "prior_auth_free_alternatives": [],
            "estimated_approval_timeline": {},
            "prior_auth_optimization": []
        }
        
        # Check original medications for prior auth requirements
        for medication in original_medications:
            try:
                pa_info = self.formulary_lookup_tool.check_prior_authorization_requirements(medication)
                
                if pa_info.get("required", False):
                    prior_auth_analysis["medications_requiring_prior_auth"].append({
                        "medication": medication,
                        "requirements": pa_info.get("requirements", []),
                        "estimated_timeline": pa_info.get("timeline", "5-10 business days"),
                        "approval_likelihood": pa_info.get("approval_likelihood", "Unknown")
                    })
                    
                    prior_auth_analysis["estimated_approval_timeline"][medication] = pa_info.get("timeline", "5-10 business days")
                    
            except Exception as e:
                logger.warning(f"Error checking prior auth for {medication}: {str(e)}")
                
        # Check alternatives for prior auth requirements
        for recommendation in recommendations:
            original_med = recommendation.get("original_medication")
            alternatives = recommendation.get("alternatives", [])
            
            pa_free_alternatives = []
            pa_required_alternatives = []
            
            for alternative in alternatives:
                alt_name = alternative.get("name")
                try:
                    pa_info = self.formulary_lookup_tool.check_prior_authorization_requirements(alt_name)
                    
                    if pa_info.get("required", False):
                        pa_required_alternatives.append({
                            "alternative": alt_name,
                            "requirements": pa_info.get("requirements", []),
                            "timeline": pa_info.get("timeline", "5-10 business days")
                        })
                    else:
                        pa_free_alternatives.append(alt_name)
                        
                except Exception as e:
                    logger.warning(f"Error checking prior auth for alternative {alt_name}: {str(e)}")
                    
            if pa_free_alternatives:
                prior_auth_analysis["prior_auth_free_alternatives"].append({
                    "original_medication": original_med,
                    "pa_free_alternatives": pa_free_alternatives
                })
                
            if pa_required_alternatives:
                prior_auth_analysis["alternatives_requiring_prior_auth"].append({
                    "original_medication": original_med,
                    "pa_required_alternatives": pa_required_alternatives
                })
                
        # Generate prior auth optimization recommendations
        for pa_free_group in prior_auth_analysis["prior_auth_free_alternatives"]:
            prior_auth_analysis["prior_auth_optimization"].append({
                "recommendation": f"Consider switching from {pa_free_group['original_medication']} to avoid prior authorization",
                "alternatives": pa_free_group["pa_free_alternatives"],
                "benefit": "Immediate access without approval delays"
            })
            
        return prior_auth_analysis
        
    def generate_coverage_optimization_recommendations(self, original_coverage: Dict, 
                                                     alternatives_coverage: Dict,
                                                     formulary_analysis: Dict,
                                                     prior_auth_analysis: Dict) -> List[Dict[str, Any]]:
        """
        Generate comprehensive coverage optimization recommendations
        """
        optimization_recommendations = []
        
        # Recommendations for non-covered medications
        for med, coverage in original_coverage.items():
            if not coverage.get("covered", False):
                optimization_recommendations.append({
                    "type": "COVERAGE_IMPROVEMENT",
                    "medication": med,
                    "issue": "Not covered by insurance",
                    "recommendation": "Consider covered alternatives or appeal process",
                    "priority": "HIGH",
                    "potential_impact": "Significant cost reduction"
                })
                
        # Recommendations for high-tier medications with better alternatives
        for opportunity in formulary_analysis.get("coverage_optimization_opportunities", []):
            optimization_recommendations.append({
                "type": "TIER_OPTIMIZATION",
                "medication": opportunity["original_medication"],
                "issue": f"Currently {opportunity['original_tier']}",
                "recommendation": f"Switch to {opportunity['alternative_medication']} ({opportunity['alternative_tier']})",
                "priority": "MODERATE",
                "potential_impact": f"Estimated savings: {opportunity['potential_savings']}"
            })
            
        # Recommendations for prior authorization avoidance
        for pa_optimization in prior_auth_analysis.get("prior_auth_optimization", []):
            optimization_recommendations.append({
                "type": "PRIOR_AUTH_AVOIDANCE",
                "medication": "Multiple medications",
                "issue": "Prior authorization required",
                "recommendation": pa_optimization["recommendation"],
                "priority": "MODERATE",
                "potential_impact": pa_optimization["benefit"]
            })
            
        # Recommendations for formulary compliance improvement
        compliance_score = formulary_analysis.get("formulary_compliance_score", 0)
        if compliance_score < 70:
            optimization_recommendations.append({
                "type": "FORMULARY_COMPLIANCE",
                "medication": "Overall regimen",
                "issue": f"Low formulary compliance ({compliance_score:.1f}%)",
                "recommendation": "Review medication regimen for formulary-preferred alternatives",
                "priority": "MODERATE",
                "potential_impact": "Improved coverage and reduced costs"
            })
            
        return optimization_recommendations
        
    def calculate_coverage_score(self, original_coverage: Dict, alternatives_coverage: Dict) -> float:
        """
        Calculate overall coverage score (0-100)
        """
        score = 0.0
        total_medications = len(original_coverage)
        
        if total_medications == 0:
            return 0.0
            
        # Score based on coverage status
        covered_count = 0
        tier_score = 0.0
        
        for med, coverage in original_coverage.items():
            if coverage.get("covered", False):
                covered_count += 1
                
                # Add tier-based scoring
                tier = coverage.get("formulary_tier", "Not Listed")
                if "tier 1" in tier.lower():
                    tier_score += 25
                elif "tier 2" in tier.lower():
                    tier_score += 20
                elif "tier 3" in tier.lower():
                    tier_score += 15
                elif "tier 4" in tier.lower():
                    tier_score += 10
                    
        # Base coverage score
        coverage_ratio = covered_count / total_medications
        base_score = coverage_ratio * 60  # 60 points for basic coverage
        
        # Tier optimization score
        tier_optimization_score = (tier_score / total_medications) if total_medications > 0 else 0
        
        # Alternative availability bonus
        alt_bonus = 0.0
        for alternatives in alternatives_coverage.values():
            if any(alt.get("covered", False) for alt in alternatives):
                alt_bonus += 5  # 5 points per medication with covered alternatives
                
        alt_bonus = min(alt_bonus, 20)  # Cap at 20 points
        
        total_score = base_score + tier_optimization_score + alt_bonus
        return min(100.0, total_score)
        
    def identify_coverage_issues(self, original_coverage: Dict, alternatives_coverage: Dict) -> List[str]:
        """
        Identify key coverage issues
        """
        issues = []
        
        # Non-covered medications
        non_covered = [med for med, coverage in original_coverage.items() if not coverage.get("covered", False)]
        if non_covered:
            issues.append(f"{len(non_covered)} medication(s) not covered: {', '.join(non_covered)}")
            
        # High-tier medications
        high_tier = [med for med, coverage in original_coverage.items() 
                    if "tier 4" in coverage.get("formulary_tier", "").lower()]
        if high_tier:
            issues.append(f"{len(high_tier)} medication(s) in highest cost tier")
            
        # Prior authorization requirements
        prior_auth = [med for med, coverage in original_coverage.items() 
                     if coverage.get("requires_prior_auth", False)]
        if prior_auth:
            issues.append(f"{len(prior_auth)} medication(s) require prior authorization")
            
        return issues
        
    def calculate_coverage_advantage(self, coverage_info: Dict) -> float:
        """
        Calculate coverage advantage score for ranking alternatives
        """
        score = 0.0
        
        if coverage_info.get("is_covered", False):
            score += 50  # Base coverage points
            
            # Tier-based scoring
            tier = coverage_info.get("tier", "Not Listed")
            if "tier 1" in tier.lower():
                score += 40
            elif "tier 2" in tier.lower():
                score += 30
            elif "tier 3" in tier.lower():
                score += 20
            elif "tier 4" in tier.lower():
                score += 10
                
            # Bonus for no prior auth
            if not coverage_info.get("prior_auth_required", False):
                score += 10
                
        return score
        
    def is_better_tier(self, tier1: str, tier2: str) -> bool:
        """
        Determine if tier1 is better (lower cost) than tier2
        """
        tier_ranking = {
            "tier 1": 1,
            "tier 2": 2,
            "tier 3": 3,
            "tier 4": 4,
            "not listed": 5,
            "error": 6
        }
        
        rank1 = tier_ranking.get(tier1.lower(), 6)
        rank2 = tier_ranking.get(tier2.lower(), 6)
        
        return rank1 < rank2
        
    def estimate_tier_savings(self, original_tier: str, alternative_tier: str) -> str:
        """
        Estimate potential savings from tier improvement
        """
        tier_costs = {
            "tier 1": 10,
            "tier 2": 30,
            "tier 3": 60,
            "tier 4": 150
        }
        
        original_cost = tier_costs.get(original_tier.lower(), 200)
        alternative_cost = tier_costs.get(alternative_tier.lower(), 200)
        
        savings = original_cost - alternative_cost
        
        if savings > 0:
            return f"${savings}/month"
        else:
            return "Minimal savings"
