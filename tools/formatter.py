"""
Formatter Tool - Formats reports and data for patient and healthcare provider consumption
"""

import logging
from typing import Dict, List, Any, Optional
from crewai.tools import BaseTool
import json
import re
from datetime import datetime

logger = logging.getLogger(__name__)

class FormatterTool(BaseTool):
    """
    Tool for formatting medication analysis data into readable reports and structured output
    """
    
    name: str = "FormatterTool"
    description: str = "Format medication analysis data into patient-friendly and technical reports with proper structure and readability"
    
    def __init__(self):
        super().__init__()
        
    def _run(self, data: Dict[str, Any], format_type: str = "patient_report") -> str:
        """
        Format data according to specified format type
        
        Args:
            data: Data to format
            format_type: Type of formatting (patient_report, technical_report, summary)
            
        Returns:
            Formatted string output
        """
        return self.format_data(data, format_type)
        
    def format_data(self, data: Dict[str, Any], format_type: str) -> str:
        """
        Format data according to specified format type
        
        Args:
            data: Data to format
            format_type: Type of formatting to apply
            
        Returns:
            Formatted output string
        """
        try:
            logger.info(f"Formatting data as {format_type}")
            
            if format_type == "patient_report":
                return self.format_patient_report(data)
            elif format_type == "technical_report":
                return self.format_technical_report(data)
            elif format_type == "executive_summary":
                return self.format_executive_summary(data)
            elif format_type == "interaction_list":
                return self.format_interaction_list(data)
            elif format_type == "cost_analysis":
                return self.format_cost_analysis(data)
            elif format_type == "safety_alert":
                return self.format_safety_alert(data)
            else:
                return self.format_generic_data(data)
                
        except Exception as e:
            logger.error(f"Error formatting data: {str(e)}")
            return f"Error formatting data: {str(e)}"
            
    def format_patient_report(self, data: Dict[str, Any]) -> str:
        """
        Format a comprehensive patient-friendly report
        """
        try:
            template = self.formatting_templates["patient_report"]
            
            # Extract key information
            medications = data.get("medications", [])
            allergies = data.get("allergies", [])
            interactions = data.get("interactions", [])
            recommendations = data.get("recommendations", [])
            cost_info = data.get("cost_analysis", {})
            coverage_info = data.get("coverage_info", {})
            
            # Build report sections
            report_sections = []
            
            # Header
            report_sections.append(self._format_header("MEDICATION SAFETY REPORT", "patient"))
            
            # Patient Overview
            overview_section = self._format_patient_overview(medications, allergies)
            report_sections.append(overview_section)
            
            # Safety Findings
            if interactions:
                safety_section = self._format_safety_findings(interactions)
                report_sections.append(safety_section)
            else:
                report_sections.append(self._format_section("✅ SAFETY STATUS", 
                    ["No significant drug interactions detected."]))
                
            # Recommendations
            if recommendations:
                rec_section = self._format_recommendations(recommendations, "patient")
                report_sections.append(rec_section)
                
            # Cost Information
            if cost_info:
                cost_section = self._format_cost_summary(cost_info, "patient")
                report_sections.append(cost_section)
                
            # Insurance Coverage
            if coverage_info:
                coverage_section = self._format_coverage_summary(coverage_info, "patient")
                report_sections.append(coverage_section)
                
            # Next Steps
            next_steps_section = self._format_next_steps(data)
            report_sections.append(next_steps_section)
            
            # Footer
            report_sections.append(self._format_footer("patient"))
            
            return "\n\n".join(report_sections)
            
        except Exception as e:
            logger.error(f"Error formatting patient report: {str(e)}")
            return f"Error generating patient report: {str(e)}"
            
    def format_technical_report(self, data: Dict[str, Any]) -> str:
        """
        Format a detailed technical report for healthcare providers
        """
        try:
            # Extract comprehensive data
            medications = data.get("medications", [])
            interactions = data.get("interactions", [])
            recommendations = data.get("recommendations", [])
            safety_data = data.get("safety_analysis", {})
            cost_data = data.get("cost_analysis", {})
            coverage_data = data.get("coverage_analysis", {})
            
            report_sections = []
            
            # Technical Header
            report_sections.append(self._format_header("TECHNICAL MEDICATION ANALYSIS", "technical"))
            
            # Executive Summary
            exec_summary = self._format_technical_executive_summary(data)
            report_sections.append(exec_summary)
            
            # Detailed Interaction Analysis
            if interactions:
                interaction_section = self._format_detailed_interactions(interactions)
                report_sections.append(interaction_section)
                
            # Clinical Recommendations
            if recommendations:
                clinical_rec_section = self._format_clinical_recommendations(recommendations)
                report_sections.append(clinical_rec_section)
                
            # Safety Assessment
            if safety_data:
                safety_section = self._format_safety_assessment(safety_data)
                report_sections.append(safety_section)
                
            # Economic Analysis
            if cost_data:
                economic_section = self._format_economic_analysis(cost_data)
                report_sections.append(economic_section)
                
            # Formulary Analysis
            if coverage_data:
                formulary_section = self._format_formulary_analysis(coverage_data)
                report_sections.append(formulary_section)
                
            # Clinical Decision Support
            decision_support = self._format_clinical_decision_support(data)
            report_sections.append(decision_support)
            
            # Technical Footer
            report_sections.append(self._format_footer("technical"))
            
            return "\n\n".join(report_sections)
            
        except Exception as e:
            logger.error(f"Error formatting technical report: {str(e)}")
            return f"Error generating technical report: {str(e)}"
            
    def format_executive_summary(self, data: Dict[str, Any]) -> str:
        """
        Format a concise executive summary
        """
        try:
            summary_lines = []
            
            # Key Metrics
            medications_count = len(data.get("medications", []))
            interactions_count = len(data.get("interactions", []))
            high_risk_count = len([i for i in data.get("interactions", []) 
                                 if i.get("risk_level") == "HIGH"])
            
            summary_lines.append("EXECUTIVE SUMMARY")
            summary_lines.append("=" * 20)
            summary_lines.append(f"Medications Analyzed: {medications_count}")
            summary_lines.append(f"Total Interactions: {interactions_count}")
            summary_lines.append(f"High-Risk Interactions: {high_risk_count}")
            
            # Risk Assessment
            overall_risk = "LOW"
            if high_risk_count > 0:
                overall_risk = "HIGH"
            elif interactions_count > 2:
                overall_risk = "MODERATE"
                
            summary_lines.append(f"Overall Risk Level: {overall_risk}")
            
            # Key Recommendations
            recommendations = data.get("recommendations", [])
            if recommendations:
                summary_lines.append("\nKey Recommendations:")
                for i, rec in enumerate(recommendations[:3], 1):
                    summary_lines.append(f"{i}. {rec.get('summary', 'Optimization recommended')}")
                    
            return "\n".join(summary_lines)
            
        except Exception as e:
            logger.error(f"Error formatting executive summary: {str(e)}")
            return f"Error generating executive summary: {str(e)}"
            
    def format_interaction_list(self, interactions: List[Dict[str, Any]]) -> str:
        """
        Format a list of drug interactions
        """
        try:
            if not interactions:
                return "No drug interactions detected."
                
            formatted_lines = []
            formatted_lines.append("DRUG INTERACTIONS")
            formatted_lines.append("=" * 20)
            
            # Group by risk level
            high_risk = [i for i in interactions if i.get("risk_level") == "HIGH"]
            moderate_risk = [i for i in interactions if i.get("risk_level") == "MODERATE"]
            low_risk = [i for i in interactions if i.get("risk_level") == "LOW"]
            
            # High Risk Interactions
            if high_risk:
                formatted_lines.append("\n🔴 HIGH RISK INTERACTIONS:")
                for interaction in high_risk:
                    drug1 = interaction.get("drug1", "Unknown")
                    drug2 = interaction.get("drug2", "Unknown")
                    description = interaction.get("description", "Interaction detected")
                    formatted_lines.append(f"• {drug1} + {drug2}: {description}")
                    
            # Moderate Risk Interactions
            if moderate_risk:
                formatted_lines.append("\n🟡 MODERATE RISK INTERACTIONS:")
                for interaction in moderate_risk:
                    drug1 = interaction.get("drug1", "Unknown")
                    drug2 = interaction.get("drug2", "Unknown")
                    description = interaction.get("description", "Interaction detected")
                    formatted_lines.append(f"• {drug1} + {drug2}: {description}")
                    
            # Low Risk Interactions
            if low_risk:
                formatted_lines.append("\n🟢 LOW RISK INTERACTIONS:")
                for interaction in low_risk:
                    drug1 = interaction.get("drug1", "Unknown")
                    drug2 = interaction.get("drug2", "Unknown")
                    description = interaction.get("description", "Interaction detected")
                    formatted_lines.append(f"• {drug1} + {drug2}: {description}")
                    
            return "\n".join(formatted_lines)
            
        except Exception as e:
            logger.error(f"Error formatting interaction list: {str(e)}")
            return f"Error formatting interactions: {str(e)}"
            
    def format_cost_analysis(self, cost_data: Dict[str, Any]) -> str:
        """
        Format cost analysis information
        """
        try:
            cost_lines = []
            cost_lines.append("COST ANALYSIS")
            cost_lines.append("=" * 15)
            
            # Current Costs
            current_monthly = cost_data.get("current_monthly_cost", 0.0)
            current_annual = cost_data.get("current_annual_cost", current_monthly * 12)
            
            cost_lines.append(f"Current Monthly Cost: ${current_monthly:.2f}")
            cost_lines.append(f"Current Annual Cost: ${current_annual:.2f}")
            
            # Potential Savings
            potential_savings = cost_data.get("potential_monthly_savings", 0.0)
            if potential_savings > 0:
                cost_lines.append(f"Potential Monthly Savings: ${potential_savings:.2f}")
                cost_lines.append(f"Potential Annual Savings: ${potential_savings * 12:.2f}")
                
            # Cost Breakdown
            individual_costs = cost_data.get("individual_costs", {})
            if individual_costs:
                cost_lines.append("\nMedication Costs:")
                for med, cost_info in individual_costs.items():
                    monthly_cost = cost_info.get("monthly_cost", 0.0)
                    cost_lines.append(f"• {med}: ${monthly_cost:.2f}/month")
                    
            # Cost-Saving Opportunities
            opportunities = cost_data.get("savings_opportunities", [])
            if opportunities:
                cost_lines.append("\nCost-Saving Opportunities:")
                for opp in opportunities[:3]:  # Top 3 opportunities
                    opp_type = opp.get("type", "Unknown")
                    description = opp.get("description", "Cost savings available")
                    savings = opp.get("monthly_savings", 0.0)
                    cost_lines.append(f"• {opp_type}: {description} (${savings:.2f}/month)")
                    
            return "\n".join(cost_lines)
            
        except Exception as e:
            logger.error(f"Error formatting cost analysis: {str(e)}")
            return f"Error formatting cost analysis: {str(e)}"
            
    def format_safety_alert(self, alert_data: Dict[str, Any]) -> str:
        """
        Format safety alerts for immediate attention
        """
        try:
            alert_lines = []
            
            severity = alert_data.get("severity", "MODERATE").upper()
            
            # Alert Header
            if severity == "CRITICAL":
                alert_lines.append("🚨 CRITICAL SAFETY ALERT 🚨")
            elif severity == "HIGH":
                alert_lines.append("⚠️  HIGH PRIORITY SAFETY ALERT")
            else:
                alert_lines.append("⚠️  SAFETY ALERT")
                
            alert_lines.append("=" * 40)
            
            # Alert Message
            message = alert_data.get("message", "Safety concern detected")
            alert_lines.append(f"ALERT: {message}")
            
            # Affected Medications
            medications = alert_data.get("medications", [])
            if medications:
                alert_lines.append(f"AFFECTED MEDICATIONS: {', '.join(medications)}")
                
            # Recommended Actions
            actions = alert_data.get("recommended_actions", [])
            if actions:
                alert_lines.append("\nRECOMMENDED ACTIONS:")
                for i, action in enumerate(actions, 1):
                    alert_lines.append(f"{i}. {action}")
                    
            # Urgency
            urgency = alert_data.get("urgency", "Standard")
            alert_lines.append(f"\nURGENCY: {urgency}")
            
            return "\n".join(alert_lines)
            
        except Exception as e:
            logger.error(f"Error formatting safety alert: {str(e)}")
            return f"Error formatting safety alert: {str(e)}"
            
    def format_generic_data(self, data: Dict[str, Any]) -> str:
        """
        Generic data formatting for any structured data
        """
        try:
            return json.dumps(data, indent=2, default=str)
        except Exception as e:
            return f"Error formatting data: {str(e)}"
            
    def _format_header(self, title: str, report_type: str) -> str:
        """
        Format report header
        """
        if report_type == "patient":
            separator = "=" * 60
            timestamp = datetime.now().strftime("%B %d, %Y at %I:%M %p")
            return f"{separator}\n{title.center(60)}\nGenerated on {timestamp}\n{separator}"
        else:  # technical
            separator = "=" * 80
            timestamp = datetime.now().isoformat()
            return f"{separator}\n{title.center(80)}\nGenerated: {timestamp}\n{separator}"
            
    def _format_footer(self, report_type: str) -> str:
        """
        Format report footer
        """
        if report_type == "patient":
            return """⚠️  IMPORTANT DISCLAIMER
This analysis is for informational purposes only and does not constitute 
medical advice. Always consult with your healthcare provider before making 
any changes to your medications.

MedSafe AI - Medication Safety Analysis System"""
        else:  # technical
            return """TECHNICAL DISCLAIMER:
This analysis is generated by MedSafe AI using current drug interaction databases 
and formulary information. Clinical judgment should always supersede algorithmic 
recommendations. Verify all drug interactions and coverage information with 
current clinical references and payer policies.

System: MedSafe AI v1.0 | Database Version: Current"""
            
    def _format_patient_overview(self, medications: List[str], allergies: List[str]) -> str:
        """
        Format patient overview section
        """
        lines = []
        lines.append("📋 YOUR MEDICATION OVERVIEW")
        lines.append("-" * 30)
        lines.append(f"Medications Being Analyzed: {len(medications)}")
        
        if medications:
            for i, med in enumerate(medications, 1):
                lines.append(f"  {i}. {med}")
                
        lines.append(f"\nKnown Allergies: {len(allergies)}")
        if allergies:
            for i, allergy in enumerate(allergies, 1):
                lines.append(f"  {i}. {allergy}")
        else:
            lines.append("  None reported")
            
        return "\n".join(lines)
        
    def _format_safety_findings(self, interactions: List[Dict[str, Any]]) -> str:
        """
        Format safety findings section
        """
        lines = []
        lines.append("🔍 SAFETY FINDINGS")
        lines.append("-" * 20)
        
        high_risk = [i for i in interactions if i.get("risk_level") == "HIGH"]
        moderate_risk = [i for i in interactions if i.get("risk_level") == "MODERATE"]
        
        if high_risk:
            lines.append("🔴 HIGH PRIORITY CONCERNS:")
            for interaction in high_risk:
                drug1 = interaction.get("drug1", "Unknown")
                drug2 = interaction.get("drug2", "Unknown") 
                description = interaction.get("description", "Interaction detected")
                lines.append(f"• {drug1} and {drug2}: {description}")
                
        if moderate_risk:
            lines.append("\n🟡 MONITOR CLOSELY:")
            for interaction in moderate_risk:
                drug1 = interaction.get("drug1", "Unknown")
                drug2 = interaction.get("drug2", "Unknown")
                description = interaction.get("description", "Interaction detected")
                lines.append(f"• {drug1} and {drug2}: {description}")
                
        return "\n".join(lines)
        
    def _format_recommendations(self, recommendations: List[Dict[str, Any]], report_type: str) -> str:
        """
        Format recommendations section
        """
        lines = []
        
        if report_type == "patient":
            lines.append("💡 RECOMMENDATIONS FOR YOU")
            lines.append("-" * 30)
            
            for i, rec in enumerate(recommendations, 1):
                medication = rec.get("original_medication", "Unknown")
                reason = rec.get("reason", "Safety optimization")
                lines.append(f"{i}. {medication}")
                lines.append(f"   Why: {reason}")
                
                alternatives = rec.get("alternatives", [])
                if alternatives:
                    safe_alts = [alt for alt in alternatives if alt.get("allergy_safe", True)]
                    if safe_alts:
                        lines.append("   Safer options to discuss with your doctor:")
                        for alt in safe_alts[:2]:  # Top 2
                            alt_name = alt.get("name", "Unknown")
                            lines.append(f"   • {alt_name}")
                lines.append("")
        else:  # technical
            lines.append("CLINICAL RECOMMENDATIONS")
            lines.append("=" * 25)
            
            for rec in recommendations:
                lines.append(f"Medication: {rec.get('original_medication', 'Unknown')}")
                lines.append(f"Priority: {rec.get('priority', 'MODERATE')}")
                lines.append(f"Rationale: {rec.get('reason', 'Clinical optimization')}")
                
                alternatives = rec.get("alternatives", [])
                if alternatives:
                    lines.append("Alternative Options:")
                    for alt in alternatives:
                        alt_name = alt.get("name", "Unknown")
                        confidence = alt.get("recommendation_confidence", 0.0)
                        lines.append(f"  • {alt_name} (Confidence: {confidence:.2f})")
                lines.append("")
                
        return "\n".join(lines)
        
    def _format_cost_summary(self, cost_info: Dict[str, Any], report_type: str) -> str:
        """
        Format cost summary section
        """
        lines = []
        
        if report_type == "patient":
            lines.append("💰 YOUR MEDICATION COSTS")
            lines.append("-" * 25)
            
            current_monthly = cost_info.get("current_monthly_cost", 0.0)
            lines.append(f"Current Monthly Cost: ${current_monthly:.2f}")
            
            potential_savings = cost_info.get("potential_monthly_savings", 0.0)
            if potential_savings > 5:
                lines.append(f"Potential Monthly Savings: ${potential_savings:.2f}")
                lines.append(f"Annual Savings Opportunity: ${potential_savings * 12:.2f}")
            else:
                lines.append("✅ Your costs appear well-optimized")
                
        return "\n".join(lines)
        
    def _format_coverage_summary(self, coverage_info: Dict[str, Any], report_type: str) -> str:
        """
        Format insurance coverage summary
        """
        lines = []
        
        if report_type == "patient":
            lines.append("💳 INSURANCE COVERAGE")
            lines.append("-" * 25)
            
            coverage_score = coverage_info.get("overall_coverage_score", 0)
            lines.append(f"Coverage Quality: {coverage_score:.0f}/100")
            
            issues = coverage_info.get("potential_coverage_issues", [])
            if issues:
                lines.append("Coverage concerns:")
                for issue in issues[:3]:  # Top 3 issues
                    lines.append(f"• {issue}")
            else:
                lines.append("✅ Good insurance coverage detected")
                
        return "\n".join(lines)
        
    def _format_next_steps(self, data: Dict[str, Any]) -> str:
        """
        Format next steps section
        """
        lines = []
        lines.append("📋 WHAT TO DO NEXT")
        lines.append("-" * 20)
        
        # Determine urgency based on findings
        interactions = data.get("interactions", [])
        high_risk_interactions = [i for i in interactions if i.get("risk_level") == "HIGH"]
        
        if high_risk_interactions:
            lines.append("1. 🚨 URGENT: Contact your doctor immediately")
            lines.append("   Show them this report and discuss the high-risk interactions")
            lines.append("")
            lines.append("2. 💊 Do not stop medications without medical advice")
            lines.append("")
            lines.append("3. 📱 Keep this report for your appointment")
        else:
            lines.append("1. 📋 Schedule a routine medication review")
            lines.append("   with your doctor or pharmacist")
            lines.append("")
            lines.append("2. 💊 Continue taking your medications as prescribed")
            lines.append("")
            lines.append("3. 💰 Ask about cost-saving opportunities")
            lines.append("   if any were identified in this report")
            
        return "\n".join(lines)
        
    def _format_section(self, title: str, content: List[str]) -> str:
        """
        Generic section formatter
        """
        lines = [title, "-" * len(title)]
        lines.extend(content)
        return "\n".join(lines)
        
    def _format_technical_executive_summary(self, data: Dict[str, Any]) -> str:
        """
        Format technical executive summary
        """
        lines = []
        lines.append("EXECUTIVE SUMMARY")
        lines.append("=" * 20)
        
        # Key metrics
        medications = data.get("medications", [])
        interactions = data.get("interactions", [])
        
        lines.append(f"Medications: {len(medications)}")
        lines.append(f"Interactions: {len(interactions)}")
        
        # Risk stratification
        high_risk = len([i for i in interactions if i.get("risk_level") == "HIGH"])
        moderate_risk = len([i for i in interactions if i.get("risk_level") == "MODERATE"])
        
        lines.append(f"High Risk: {high_risk}")
        lines.append(f"Moderate Risk: {moderate_risk}")
        
        # Overall assessment
        if high_risk > 0:
            lines.append("Overall Risk: HIGH - Immediate intervention recommended")
        elif moderate_risk > 2:
            lines.append("Overall Risk: MODERATE - Review and optimization recommended")
        else:
            lines.append("Overall Risk: LOW - Routine monitoring appropriate")
            
        return "\n".join(lines)
        
    def _format_detailed_interactions(self, interactions: List[Dict[str, Any]]) -> str:
        """
        Format detailed interaction analysis
        """
        lines = []
        lines.append("DETAILED INTERACTION ANALYSIS")
        lines.append("=" * 35)
        
        for i, interaction in enumerate(interactions, 1):
            lines.append(f"\n{i}. {interaction.get('drug1', 'Unknown')} ↔ {interaction.get('drug2', 'Unknown')}")
            lines.append(f"   Risk Level: {interaction.get('risk_level', 'Unknown')}")
            lines.append(f"   Mechanism: {interaction.get('mechanism', 'Unknown')}")
            lines.append(f"   Clinical Significance: {interaction.get('clinical_significance', 'Unknown')}")
            
            description = interaction.get("description", "")
            if description:
                lines.append(f"   Description: {description}")
                
        return "\n".join(lines)
        
    def _format_clinical_recommendations(self, recommendations: List[Dict[str, Any]]) -> str:
        """
        Format clinical recommendations
        """
        lines = []
        lines.append("CLINICAL RECOMMENDATIONS")
        lines.append("=" * 25)
        
        for i, rec in enumerate(recommendations, 1):
            lines.append(f"\n{i}. {rec.get('original_medication', 'Unknown')}")
            lines.append(f"   Priority: {rec.get('priority', 'MODERATE')}")
            lines.append(f"   Clinical Rationale: {rec.get('reason', 'Optimization recommended')}")
            
            alternatives = rec.get("alternatives", [])
            if alternatives:
                lines.append("   Therapeutic Alternatives:")
                for alt in alternatives[:3]:  # Top 3
                    name = alt.get("name", "Unknown")
                    confidence = alt.get("recommendation_confidence", 0.0)
                    safety = alt.get("safety_score", 0.0)
                    lines.append(f"     • {name} (Safety: {safety:.2f}, Confidence: {confidence:.2f})")
                    
        return "\n".join(lines)
        
    def _format_safety_assessment(self, safety_data: Dict[str, Any]) -> str:
        """
        Format safety assessment section
        """
        lines = []
        lines.append("SAFETY ASSESSMENT")
        lines.append("=" * 20)
        
        # Overall safety score
        safety_score = safety_data.get("overall_safety_score", 0)
        lines.append(f"Overall Safety Score: {safety_score:.1f}/100")
        
        # Critical alerts
        critical_alerts = safety_data.get("critical_alerts", [])
        if critical_alerts:
            lines.append("\nCritical Safety Alerts:")
            for alert in critical_alerts:
                lines.append(f"• {alert}")
                
        # Allergy analysis
        unsafe_meds = safety_data.get("original_medications_safety", {}).get("unsafe_medications", [])
        if unsafe_meds:
            lines.append("\nAllergy Conflicts:")
            for unsafe in unsafe_meds:
                med = unsafe.get("medication", "Unknown")
                allergies = unsafe.get("conflicting_allergies", [])
                lines.append(f"• {med}: {', '.join(allergies)}")
                
        return "\n".join(lines)
        
    def _format_economic_analysis(self, cost_data: Dict[str, Any]) -> str:
        """
        Format economic analysis section
        """
        lines = []
        lines.append("ECONOMIC ANALYSIS")
        lines.append("=" * 20)
        
        # Current costs
        current_monthly = cost_data.get("original_medications_costs", {}).get("total_monthly_cost", 0.0)
        lines.append(f"Current Monthly Cost: ${current_monthly:.2f}")
        lines.append(f"Annualized Cost: ${current_monthly * 12:.2f}")
        
        # Optimization potential
        potential_savings = cost_data.get("cost_comparison", {}).get("total_potential_savings", 0.0)
        if potential_savings > 0:
            lines.append(f"Optimization Potential: ${potential_savings:.2f}/month")
            lines.append(f"Annual Savings Opportunity: ${potential_savings * 12:.2f}")
            
        # Cost optimization score
        optimization_score = cost_data.get("cost_optimization_score", 0)
        lines.append(f"Cost Optimization Score: {optimization_score:.1f}/100")
        
        return "\n".join(lines)
        
    def _format_formulary_analysis(self, coverage_data: Dict[str, Any]) -> str:
        """
        Format formulary analysis section
        """
        lines = []
        lines.append("FORMULARY ANALYSIS")
        lines.append("=" * 20)
        
        # Coverage summary
        coverage_score = coverage_data.get("overall_coverage_score", 0)
        lines.append(f"Formulary Compliance Score: {coverage_score:.1f}/100")
        
        # Tier distribution
        formulary_analysis = coverage_data.get("formulary_analysis", {})
        tier_dist = formulary_analysis.get("tier_distribution", {})
        
        lines.append("\nTier Distribution:")
        for tier, count in tier_dist.items():
            if count > 0:
                lines.append(f"• {tier.replace('_', ' ').title()}: {count}")
                
        # Coverage issues
        coverage_issues = coverage_data.get("potential_coverage_issues", [])
        if coverage_issues:
            lines.append("\nCoverage Concerns:")
            for issue in coverage_issues:
                lines.append(f"• {issue}")
                
        return "\n".join(lines)
        
    def _format_clinical_decision_support(self, data: Dict[str, Any]) -> str:
        """
        Format clinical decision support section
        """
        lines = []
        lines.append("CLINICAL DECISION SUPPORT")
        lines.append("=" * 30)
        
        # Priority actions
        interactions = data.get("interactions", [])
        high_risk_interactions = [i for i in interactions if i.get("risk_level") == "HIGH"]
        
        if high_risk_interactions:
            lines.append("IMMEDIATE ACTIONS REQUIRED:")
            lines.append("1. Review high-risk drug interactions")
            lines.append("2. Consider medication adjustments")
            lines.append("3. Implement enhanced monitoring")
        else:
            lines.append("ROUTINE ACTIONS:")
            lines.append("1. Continue current medication regimen")
            lines.append("2. Standard monitoring protocols")
            lines.append("3. Consider optimization opportunities")
            
        # Follow-up recommendations
        lines.append("\nFOLLOW-UP RECOMMENDATIONS:")
        lines.append("• Review in 30 days if changes made")
        lines.append("• Monitor for adverse effects")
        lines.append("• Patient education on drug interactions")
        
        return "\n".join(lines)
        
    def _initialize_formatting_templates(self) -> Dict[str, Dict[str, Any]]:
        """
        Initialize formatting templates
        """
        return {
            "patient_report": {
                "style": "patient_friendly",
                "sections": ["overview", "safety", "recommendations", "cost", "next_steps"],
                "max_line_length": 80,
                "use_icons": True
            },
            "technical_report": {
                "style": "clinical",
                "sections": ["summary", "interactions", "recommendations", "safety", "economics"],
                "max_line_length": 100,
                "use_icons": False
            },
            "executive_summary": {
                "style": "concise",
                "sections": ["metrics", "risk_assessment", "key_findings"],
                "max_line_length": 60,
                "use_icons": False
            }
        }
        
    def _initialize_style_guides(self) -> Dict[str, Dict[str, Any]]:
        """
        Initialize style guides for different report types
        """
        return {
            "patient_friendly": {
                "tone": "supportive",
                "language_level": "general",
                "use_medical_terms": False,
                "emphasis_symbols": ["✅", "⚠️", "🚨", "💊", "💰"]
            },
            "clinical": {
                "tone": "professional",
                "language_level": "medical",
                "use_medical_terms": True,
                "emphasis_symbols": ["•", "→", "↔"]
            },
            "concise": {
                "tone": "direct",
                "language_level": "business",
                "use_medical_terms": True,
                "emphasis_symbols": ["•", "-"]
            }
        }
