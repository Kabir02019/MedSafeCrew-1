"""
Report Generator Agent - Creates comprehensive patient and technical reports
"""

import logging
from typing import List, Dict, Any
from crewai import Agent
from tools.formatter import FormatterTool
from utils.memory import MemoryManager

logger = logging.getLogger(__name__)

class ReportGeneratorAgent:
    """
    Agent specialized in generating comprehensive medication safety reports
    """
    
    def __init__(self):
        self.memory_manager = MemoryManager()
        self.formatter_tool = FormatterTool()
        self.setup_agent()
        
    def setup_agent(self):
        """Initialize the report generator agent"""
        self.agent = Agent(
            role="Medical Report Specialist",
            goal="Generate comprehensive, clear, and actionable medication safety reports for both patients and healthcare providers",
            backstory="""You are a clinical documentation specialist with expertise in medical 
            communication and patient education. Your role is to synthesize complex medication 
            analysis data into clear, actionable reports that patients can understand and 
            healthcare providers can act upon. You excel at translating technical medical 
            information into accessible language while maintaining clinical accuracy.""",
            tools=[self.formatter_tool],
            verbose=True,
            memory=True
        )
        
    def generate_reports(self, session_id: str) -> Dict[str, Any]:
        """
        Generate comprehensive patient and technical reports
        
        Args:
            session_id: Session identifier for memory management
            
        Returns:
            Generated reports and summary information
        """
        try:
            logger.info("Starting comprehensive report generation")
            
            # Gather all analysis data from memory
            analysis_data = self.gather_analysis_data(session_id)
            
            # Generate patient-friendly report
            patient_report = self.generate_patient_report(analysis_data)
            
            # Generate technical report for healthcare providers
            technical_report = self.generate_technical_report(analysis_data)
            
            # Generate executive summary
            executive_summary = self.generate_executive_summary(analysis_data)
            
            # Create action items and recommendations
            action_items = self.generate_action_items(analysis_data)
            
            # Compile report package
            report_package = {
                "patient_report": patient_report,
                "technical_report": technical_report,
                "executive_summary": executive_summary,
                "action_items": action_items,
                "report_metadata": {
                    "session_id": session_id,
                    "generation_timestamp": self.memory_manager.get_timestamp(),
                    "analysis_completeness": self.assess_analysis_completeness(analysis_data),
                    "report_version": "1.0"
                }
            }
            
            # Store reports in memory
            self.memory_manager.store_context(session_id, "report_generation", report_package)
            
            logger.info("Report generation completed successfully")
            return report_package
            
        except Exception as e:
            logger.error(f"Error in report generation: {str(e)}")
            error_result = {
                "error": str(e),
                "report_generation_status": "failed",
                "patient_report": f"Report generation failed: {str(e)}",
                "technical_report": f"Technical report generation failed: {str(e)}"
            }
            self.memory_manager.store_context(session_id, "report_generation_error", error_result)
            return error_result
            
    def gather_analysis_data(self, session_id: str) -> Dict[str, Any]:
        """
        Gather all analysis data from previous agent executions
        """
        analysis_data = {
            "input_data": self.memory_manager.get_context(session_id, "input") or {},
            "drug_interactions": self.memory_manager.get_context(session_id, "drug_interactions") or {},
            "alternative_recommendations": self.memory_manager.get_context(session_id, "alternative_recommendations") or {},
            "patient_safety": self.memory_manager.get_context(session_id, "patient_safety") or {},
            "insurance_coverage": self.memory_manager.get_context(session_id, "insurance_coverage") or {},
            "cost_estimation": self.memory_manager.get_context(session_id, "cost_estimation") or {}
        }
        
        return analysis_data
        
    def generate_patient_report(self, analysis_data: Dict[str, Any]) -> str:
        """
        Generate patient-friendly report
        """
        try:
            # Extract key data
            input_data = analysis_data.get("input_data", {})
            interactions_data = analysis_data.get("drug_interactions", {})
            recommendations_data = analysis_data.get("alternative_recommendations", {})
            safety_data = analysis_data.get("patient_safety", {})
            coverage_data = analysis_data.get("insurance_coverage", {})
            cost_data = analysis_data.get("cost_estimation", {})
            
            medications = input_data.get("medications", [])
            allergies = input_data.get("allergies", [])
            
            # Build patient report sections
            report_sections = []
            
            # Header
            report_sections.append("=" * 60)
            report_sections.append("MEDSAFE AI - MEDICATION SAFETY REPORT")
            report_sections.append("=" * 60)
            report_sections.append("")
            
            # Overview section
            report_sections.append("📋 OVERVIEW")
            report_sections.append("-" * 20)
            report_sections.append(f"Medications Analyzed: {len(medications)}")
            if medications:
                report_sections.append(f"• {', '.join(medications)}")
            report_sections.append(f"Known Allergies: {len(allergies)}")
            if allergies:
                report_sections.append(f"• {', '.join(allergies)}")
            report_sections.append("")
            
            # Safety Alert Section
            critical_alerts = safety_data.get("critical_alerts", [])
            if critical_alerts:
                report_sections.append("🚨 IMPORTANT SAFETY ALERTS")
                report_sections.append("-" * 30)
                for alert in critical_alerts:
                    report_sections.append(f"⚠️  {alert}")
                report_sections.append("")
                
            # Drug Interactions Section
            high_risk_interactions = interactions_data.get("risk_classification", {}).get("high_risk_interactions", [])
            moderate_risk_interactions = interactions_data.get("risk_classification", {}).get("moderate_risk_interactions", [])
            
            if high_risk_interactions or moderate_risk_interactions:
                report_sections.append("💊 DRUG INTERACTION FINDINGS")
                report_sections.append("-" * 35)
                
                if high_risk_interactions:
                    report_sections.append("🔴 HIGH PRIORITY INTERACTIONS:")
                    for interaction in high_risk_interactions:
                        drug1 = interaction.get("drug1", "Unknown")
                        drug2 = interaction.get("drug2", "Unknown")
                        description = interaction.get("description", "Interaction detected")
                        report_sections.append(f"• {drug1} + {drug2}: {description}")
                    report_sections.append("")
                    
                if moderate_risk_interactions:
                    report_sections.append("🟡 MODERATE PRIORITY INTERACTIONS:")
                    for interaction in moderate_risk_interactions:
                        drug1 = interaction.get("drug1", "Unknown")
                        drug2 = interaction.get("drug2", "Unknown")
                        description = interaction.get("description", "Interaction detected")
                        report_sections.append(f"• {drug1} + {drug2}: {description}")
                    report_sections.append("")
            else:
                report_sections.append("✅ DRUG INTERACTIONS: No major interactions detected")
                report_sections.append("")
                
            # Medication Recommendations Section
            recommendations = recommendations_data.get("recommendations", [])
            if recommendations:
                report_sections.append("💡 MEDICATION RECOMMENDATIONS")
                report_sections.append("-" * 35)
                
                for rec in recommendations:
                    original_med = rec.get("original_medication", "Unknown")
                    reason = rec.get("reason", "Safety optimization")
                    alternatives = rec.get("alternatives", [])
                    
                    report_sections.append(f"📌 {original_med}:")
                    report_sections.append(f"   Reason: {reason}")
                    
                    if alternatives:
                        safe_alternatives = [alt for alt in alternatives if alt.get("allergy_safe", True)]
                        if safe_alternatives:
                            report_sections.append("   Safer alternatives:")
                            for alt in safe_alternatives[:2]:  # Show top 2
                                alt_name = alt.get("name", "Unknown")
                                confidence = alt.get("recommendation_confidence", 0.0)
                                report_sections.append(f"   • {alt_name} (Confidence: {confidence*100:.0f}%)")
                    report_sections.append("")
            else:
                report_sections.append("✅ MEDICATION RECOMMENDATIONS: Current medications appear optimal")
                report_sections.append("")
                
            # Allergy Safety Section
            unsafe_medications = safety_data.get("original_medications_safety", {}).get("unsafe_medications", [])
            if unsafe_medications:
                report_sections.append("🛡️ ALLERGY SAFETY CONCERNS")
                report_sections.append("-" * 30)
                for unsafe_med in unsafe_medications:
                    med_name = unsafe_med.get("medication", "Unknown")
                    conflicting_allergies = unsafe_med.get("conflicting_allergies", [])
                    report_sections.append(f"⚠️  {med_name} conflicts with: {', '.join(conflicting_allergies)}")
                report_sections.append("")
            else:
                report_sections.append("✅ ALLERGY SAFETY: No allergy conflicts detected")
                report_sections.append("")
                
            # Insurance Coverage Section
            coverage_score = coverage_data.get("overall_coverage_score", 0)
            coverage_issues = coverage_data.get("potential_coverage_issues", [])
            
            report_sections.append("💳 INSURANCE COVERAGE SUMMARY")
            report_sections.append("-" * 35)
            report_sections.append(f"Coverage Score: {coverage_score:.0f}/100")
            
            if coverage_issues:
                report_sections.append("Coverage concerns:")
                for issue in coverage_issues:
                    report_sections.append(f"• {issue}")
            else:
                report_sections.append("✅ Good insurance coverage detected")
            report_sections.append("")
            
            # Cost Summary Section
            cost_summary = cost_data.get("monthly_cost_summary", {})
            current_monthly = cost_summary.get("current_monthly_total", 0.0)
            potential_savings = cost_summary.get("potential_monthly_savings", 0.0)
            
            report_sections.append("💰 COST SUMMARY")
            report_sections.append("-" * 20)
            report_sections.append(f"Current Monthly Cost: ${current_monthly:.2f}")
            if potential_savings > 5:
                report_sections.append(f"Potential Monthly Savings: ${potential_savings:.2f}")
                report_sections.append(f"Annual Savings: ${potential_savings * 12:.2f}")
            else:
                report_sections.append("✅ Costs appear optimized")
            report_sections.append("")
            
            # Next Steps Section
            report_sections.append("📋 RECOMMENDED NEXT STEPS")
            report_sections.append("-" * 30)
            
            if critical_alerts or high_risk_interactions or unsafe_medications:
                report_sections.append("1. 🚨 URGENT: Contact your healthcare provider immediately")
                report_sections.append("   to discuss safety concerns identified in this report.")
            
            if recommendations:
                report_sections.append("2. 💊 Schedule appointment to discuss medication alternatives")
                report_sections.append("   and potential improvements to your regimen.")
                
            if potential_savings > 20:
                report_sections.append("3. 💰 Review cost-saving opportunities with your pharmacist")
                report_sections.append("   to reduce your medication expenses.")
                
            report_sections.append("4. 📱 Keep this report for your next medical appointment")
            report_sections.append("5. 🔄 Consider re-analysis if medications change")
            report_sections.append("")
            
            # Disclaimer
            report_sections.append("⚠️  IMPORTANT DISCLAIMER")
            report_sections.append("-" * 25)
            report_sections.append("This analysis is for informational purposes only and does not")
            report_sections.append("constitute medical advice. Always consult with your healthcare")
            report_sections.append("provider before making any changes to your medications.")
            report_sections.append("")
            report_sections.append("=" * 60)
            
            return "\n".join(report_sections)
            
        except Exception as e:
            logger.error(f"Error generating patient report: {str(e)}")
            return f"Patient report generation failed: {str(e)}"
            
    def generate_technical_report(self, analysis_data: Dict[str, Any]) -> str:
        """
        Generate technical report for healthcare providers
        """
        try:
            # Extract all analysis data
            input_data = analysis_data.get("input_data", {})
            interactions_data = analysis_data.get("drug_interactions", {})
            recommendations_data = analysis_data.get("alternative_recommendations", {})
            safety_data = analysis_data.get("patient_safety", {})
            coverage_data = analysis_data.get("insurance_coverage", {})
            cost_data = analysis_data.get("cost_estimation", {})
            
            # Build technical report
            report_sections = []
            
            # Header
            report_sections.append("=" * 80)
            report_sections.append("MEDSAFE AI - TECHNICAL ANALYSIS REPORT")
            report_sections.append("=" * 80)
            report_sections.append("")
            
            # Executive Summary
            report_sections.append("EXECUTIVE SUMMARY")
            report_sections.append("=" * 20)
            
            medications = input_data.get("medications", [])
            allergies = input_data.get("allergies", [])
            
            overall_risk_score = interactions_data.get("risk_classification", {}).get("overall_risk_score", 0)
            safety_score = safety_data.get("overall_safety_score", 100)
            coverage_score = coverage_data.get("overall_coverage_score", 0)
            cost_optimization_score = cost_data.get("cost_optimization_score", 0)
            
            report_sections.append(f"Patient Medications: {len(medications)} ({', '.join(medications)})")
            report_sections.append(f"Known Allergies: {len(allergies)} ({', '.join(allergies) if allergies else 'None'})")
            report_sections.append(f"Interaction Risk Score: {overall_risk_score:.1f}/100")
            report_sections.append(f"Safety Score: {safety_score:.1f}/100")
            report_sections.append(f"Coverage Score: {coverage_score:.1f}/100")
            report_sections.append(f"Cost Optimization Score: {cost_optimization_score:.1f}/100")
            report_sections.append("")
            
            # Drug Interaction Analysis
            report_sections.append("DRUG INTERACTION ANALYSIS")
            report_sections.append("=" * 30)
            
            pairwise_interactions = interactions_data.get("pairwise_interactions", [])
            risk_classification = interactions_data.get("risk_classification", {})
            
            report_sections.append(f"Total Interactions Detected: {len(pairwise_interactions)}")
            report_sections.append(f"High Risk: {risk_classification.get('high_risk_count', 0)}")
            report_sections.append(f"Moderate Risk: {risk_classification.get('moderate_risk_count', 0)}")
            report_sections.append("")
            
            if pairwise_interactions:
                report_sections.append("Detailed Interaction Analysis:")
                for interaction in pairwise_interactions:
                    drug1 = interaction.get("drug1", "Unknown")
                    drug2 = interaction.get("drug2", "Unknown")
                    risk_level = interaction.get("risk_level", "UNKNOWN")
                    mechanism = interaction.get("mechanism", "Unknown")
                    description = interaction.get("description", "No description")
                    
                    report_sections.append(f"• {drug1} ↔ {drug2}")
                    report_sections.append(f"  Risk Level: {risk_level}")
                    report_sections.append(f"  Mechanism: {mechanism}")
                    report_sections.append(f"  Description: {description}")
                    report_sections.append("")
            
            # Alternative Recommendations Analysis
            report_sections.append("ALTERNATIVE RECOMMENDATIONS ANALYSIS")
            report_sections.append("=" * 40)
            
            recommendations = recommendations_data.get("recommendations", [])
            report_sections.append(f"Medications Requiring Alternatives: {len(recommendations)}")
            
            for rec in recommendations:
                original_med = rec.get("original_medication", "Unknown")
                reason = rec.get("reason", "Unknown")
                priority = rec.get("priority", "MODERATE")
                alternatives = rec.get("alternatives", [])
                
                report_sections.append(f"• {original_med} (Priority: {priority})")
                report_sections.append(f"  Reason: {reason}")
                report_sections.append(f"  Alternatives Available: {len(alternatives)}")
                
                for alt in alternatives[:3]:  # Show top 3
                    alt_name = alt.get("name", "Unknown")
                    confidence = alt.get("recommendation_confidence", 0.0)
                    safety_score = alt.get("safety_score", 0.0)
                    report_sections.append(f"    - {alt_name} (Confidence: {confidence:.2f}, Safety: {safety_score:.2f})")
                report_sections.append("")
                
            # Patient Safety Analysis
            report_sections.append("PATIENT SAFETY ANALYSIS")
            report_sections.append("=" * 25)
            
            original_safety = safety_data.get("original_medications_safety", {})
            contraindications = safety_data.get("contraindications", {})
            cross_sensitivity = safety_data.get("cross_sensitivity_analysis", {})
            
            unsafe_meds = original_safety.get("unsafe_medications", [])
            caution_meds = original_safety.get("caution_medications", [])
            
            report_sections.append(f"Unsafe Medications (Allergy Conflicts): {len(unsafe_meds)}")
            report_sections.append(f"Medications Requiring Caution: {len(caution_meds)}")
            report_sections.append(f"Cross-Sensitivity Reactions: {len(cross_sensitivity.get('potential_cross_reactions', []))}")
            report_sections.append("")
            
            if unsafe_meds:
                report_sections.append("Critical Allergy Conflicts:")
                for unsafe in unsafe_meds:
                    med = unsafe.get("medication", "Unknown")
                    allergies = unsafe.get("conflicting_allergies", [])
                    severity = unsafe.get("severity", "Unknown")
                    report_sections.append(f"• {med}: Conflicts with {', '.join(allergies)} (Severity: {severity})")
                report_sections.append("")
                
            # Insurance Coverage Analysis
            report_sections.append("INSURANCE COVERAGE ANALYSIS")
            report_sections.append("=" * 30)
            
            original_coverage = coverage_data.get("original_medications_coverage", {})
            formulary_analysis = coverage_data.get("formulary_analysis", {})
            prior_auth = coverage_data.get("prior_authorization", {})
            
            covered_count = sum(1 for cov in original_coverage.values() if cov.get("covered", False))
            total_meds = len(original_coverage)
            
            report_sections.append(f"Medications Covered: {covered_count}/{total_meds}")
            report_sections.append(f"Formulary Compliance Score: {formulary_analysis.get('formulary_compliance_score', 0):.1f}%")
            report_sections.append(f"Prior Authorization Required: {len(prior_auth.get('medications_requiring_prior_auth', []))}")
            report_sections.append("")
            
            # Detailed coverage breakdown
            report_sections.append("Coverage Details:")
            for med, coverage in original_coverage.items():
                tier = coverage.get("formulary_tier", "Not Listed")
                copay = coverage.get("copay_estimate", "Unknown")
                prior_auth_req = coverage.get("requires_prior_auth", False)
                report_sections.append(f"• {med}: {tier}, Copay: {copay}, Prior Auth: {'Yes' if prior_auth_req else 'No'}")
            report_sections.append("")
            
            # Cost Analysis
            report_sections.append("COST ANALYSIS")
            report_sections.append("=" * 15)
            
            original_costs = cost_data.get("original_medications_costs", {})
            cost_comparison = cost_data.get("cost_comparison", {})
            annual_projections = cost_data.get("annual_projections", {})
            
            current_monthly = original_costs.get("total_monthly_cost", 0.0)
            potential_savings = cost_comparison.get("total_potential_savings", 0.0)
            
            report_sections.append(f"Current Monthly Cost: ${current_monthly:.2f}")
            report_sections.append(f"Annual Cost: ${current_monthly * 12:.2f}")
            report_sections.append(f"Potential Monthly Savings: ${potential_savings:.2f}")
            report_sections.append(f"Potential Annual Savings: ${potential_savings * 12:.2f}")
            report_sections.append("")
            
            # Individual medication costs
            individual_costs = original_costs.get("individual_costs", {})
            if individual_costs:
                report_sections.append("Individual Medication Costs:")
                for med, cost_info in individual_costs.items():
                    monthly_cost = cost_info.get("monthly_cost", 0.0)
                    tier = cost_info.get("formulary_tier", "Unknown")
                    report_sections.append(f"• {med}: ${monthly_cost:.2f}/month ({tier})")
                report_sections.append("")
            
            # Clinical Recommendations
            report_sections.append("CLINICAL RECOMMENDATIONS")
            report_sections.append("=" * 25)
            
            priority_actions = interactions_data.get("risk_classification", {}).get("priority_actions", [])
            safety_recommendations = safety_data.get("safety_recommendations", [])
            
            all_recommendations = priority_actions + [rec.get("action", "") for rec in safety_recommendations]
            
            if all_recommendations:
                for i, rec in enumerate(all_recommendations, 1):
                    if rec:
                        report_sections.append(f"{i}. {rec}")
            else:
                report_sections.append("No specific clinical recommendations at this time.")
            report_sections.append("")
            
            # Analysis Metadata
            report_sections.append("ANALYSIS METADATA")
            report_sections.append("=" * 20)
            report_sections.append(f"Analysis Timestamp: {self.memory_manager.get_timestamp()}")
            report_sections.append(f"MedSafe AI Version: 1.0")
            report_sections.append(f"Analysis Completeness: {self.assess_analysis_completeness(analysis_data)*100:.0f}%")
            report_sections.append("")
            report_sections.append("=" * 80)
            
            return "\n".join(report_sections)
            
        except Exception as e:
            logger.error(f"Error generating technical report: {str(e)}")
            return f"Technical report generation failed: {str(e)}"
            
    def generate_executive_summary(self, analysis_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Generate executive summary with key metrics
        """
        try:
            input_data = analysis_data.get("input_data", {})
            interactions_data = analysis_data.get("drug_interactions", {})
            safety_data = analysis_data.get("patient_safety", {})
            coverage_data = analysis_data.get("insurance_coverage", {})
            cost_data = analysis_data.get("cost_estimation", {})
            
            # Key metrics
            medications_count = len(input_data.get("medications", []))
            allergies_count = len(input_data.get("allergies", []))
            
            high_risk_interactions = len(interactions_data.get("risk_classification", {}).get("high_risk_interactions", []))
            moderate_risk_interactions = len(interactions_data.get("risk_classification", {}).get("moderate_risk_interactions", []))
            
            unsafe_medications = len(safety_data.get("original_medications_safety", {}).get("unsafe_medications", []))
            
            current_monthly_cost = cost_data.get("monthly_cost_summary", {}).get("current_monthly_total", 0.0)
            potential_monthly_savings = cost_data.get("monthly_cost_summary", {}).get("potential_monthly_savings", 0.0)
            
            # Risk assessment
            overall_risk = "LOW"
            if high_risk_interactions > 0 or unsafe_medications > 0:
                overall_risk = "HIGH"
            elif moderate_risk_interactions > 0:
                overall_risk = "MODERATE"
            
            return {
                "medications_analyzed": medications_count,
                "allergies_considered": allergies_count,
                "high_risk_interactions": high_risk_interactions,
                "moderate_risk_interactions": moderate_risk_interactions,
                "unsafe_medications": unsafe_medications,
                "overall_risk_level": overall_risk,
                "current_monthly_cost": current_monthly_cost,
                "potential_monthly_savings": potential_monthly_savings,
                "analysis_quality": self.assess_analysis_completeness(analysis_data)
            }
            
        except Exception as e:
            logger.error(f"Error generating executive summary: {str(e)}")
            return {"error": str(e)}
            
    def generate_action_items(self, analysis_data: Dict[str, Any]) -> List[Dict[str, Any]]:
        """
        Generate prioritized action items
        """
        action_items = []
        
        try:
            # Safety-critical actions
            safety_data = analysis_data.get("patient_safety", {})
            critical_alerts = safety_data.get("critical_alerts", [])
            
            if critical_alerts:
                action_items.append({
                    "priority": "URGENT",
                    "category": "SAFETY",
                    "action": "Address critical safety alerts immediately",
                    "details": critical_alerts,
                    "timeline": "Immediate"
                })
                
            # High-risk interaction actions
            interactions_data = analysis_data.get("drug_interactions", {})
            high_risk_interactions = interactions_data.get("risk_classification", {}).get("high_risk_interactions", [])
            
            if high_risk_interactions:
                action_items.append({
                    "priority": "HIGH",
                    "category": "INTERACTIONS",
                    "action": "Review high-risk drug interactions",
                    "details": f"{len(high_risk_interactions)} high-risk interactions detected",
                    "timeline": "Within 24 hours"
                })
                
            # Medication optimization actions
            recommendations_data = analysis_data.get("alternative_recommendations", {})
            high_priority_recs = [r for r in recommendations_data.get("recommendations", []) 
                                if r.get("priority") == "HIGH"]
            
            if high_priority_recs:
                action_items.append({
                    "priority": "HIGH",
                    "category": "OPTIMIZATION",
                    "action": "Consider high-priority medication alternatives",
                    "details": f"{len(high_priority_recs)} medications have high-priority alternatives",
                    "timeline": "Next appointment"
                })
                
            # Cost optimization actions
            cost_data = analysis_data.get("cost_estimation", {})
            potential_savings = cost_data.get("monthly_cost_summary", {}).get("potential_monthly_savings", 0.0)
            
            if potential_savings > 50:
                action_items.append({
                    "priority": "MODERATE",
                    "category": "COST",
                    "action": "Explore cost-saving opportunities",
                    "details": f"Potential savings: ${potential_savings:.2f}/month",
                    "timeline": "Within 2 weeks"
                })
                
            # Coverage optimization actions
            coverage_data = analysis_data.get("insurance_coverage", {})
            coverage_issues = coverage_data.get("potential_coverage_issues", [])
            
            if coverage_issues:
                action_items.append({
                    "priority": "MODERATE",
                    "category": "COVERAGE",
                    "action": "Address insurance coverage issues",
                    "details": coverage_issues,
                    "timeline": "Within 1 week"
                })
                
            # Sort by priority
            priority_order = {"URGENT": 0, "HIGH": 1, "MODERATE": 2, "LOW": 3}
            action_items.sort(key=lambda x: priority_order.get(x["priority"], 4))
            
            return action_items
            
        except Exception as e:
            logger.error(f"Error generating action items: {str(e)}")
            return [{"priority": "HIGH", "category": "ERROR", "action": f"Review analysis error: {str(e)}"}]
            
    def assess_analysis_completeness(self, analysis_data: Dict[str, Any]) -> float:
        """
        Assess the completeness of the analysis (0.0 to 1.0)
        """
        completeness_score = 0.0
        total_components = 6
        
        # Check each analysis component
        if analysis_data.get("input_data"):
            completeness_score += 1
        if analysis_data.get("drug_interactions"):
            completeness_score += 1
        if analysis_data.get("alternative_recommendations"):
            completeness_score += 1
        if analysis_data.get("patient_safety"):
            completeness_score += 1
        if analysis_data.get("insurance_coverage"):
            completeness_score += 1
        if analysis_data.get("cost_estimation"):
            completeness_score += 1
            
        return completeness_score / total_components
