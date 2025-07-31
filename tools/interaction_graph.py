"""
Drug Interaction Graph Tool - Custom tool for analyzing interaction networks and risk patterns
"""

import logging
from typing import Dict, List, Any, Tuple
from crewai.tools import BaseTool
import json

logger = logging.getLogger(__name__)

class DrugInteractionGraphTool(BaseTool):
    """
    Custom tool for analyzing drug interaction networks using graph-based analysis
    """
    
    name: str = "DrugInteractionGraphTool"
    description: str = "Analyze drug interaction networks, calculate risk scores, and identify interaction patterns using graph analysis"
    
    def __init__(self):
        super().__init__()
        
    def _run(self, medications: List[str]) -> Dict[str, Any]:
        """
        Analyze interaction network for given medications
        
        Args:
            medications: List of medication names
            
        Returns:
            Network analysis results
        """
        return self.analyze_interaction_network(medications)
        
    def analyze_interaction_network(self, medications: List[str]) -> Dict[str, Any]:
        """
        Perform comprehensive interaction network analysis
        
        Args:
            medications: List of medication names
            
        Returns:
            Network analysis results including complexity, risk paths, and recommendations
        """
        try:
            logger.info(f"Analyzing interaction network for {len(medications)} medications")
            
            # Normalize medication names
            normalized_meds = [med.lower().strip() for med in medications]
            
            # Build interaction graph
            interaction_graph = self._build_interaction_graph(normalized_meds)
            
            # Calculate network metrics
            network_metrics = self._calculate_network_metrics(interaction_graph, normalized_meds)
            
            # Identify critical paths and clusters
            critical_analysis = self._identify_critical_interactions(interaction_graph, normalized_meds)
            
            # Calculate overall complexity score
            complexity_score = self._calculate_complexity_score(network_metrics, critical_analysis)
            
            # Generate risk-based recommendations
            recommendations = self._generate_network_recommendations(
                interaction_graph, network_metrics, critical_analysis
            )
            
            # Compile network analysis results
            network_analysis = {
                "medications_analyzed": medications,
                "interaction_graph": interaction_graph,
                "network_metrics": network_metrics,
                "critical_analysis": critical_analysis,
                "complexity_score": complexity_score,
                "risk_assessment": self._assess_network_risk(complexity_score, critical_analysis),
                "optimization_recommendations": recommendations,
                "interaction_patterns": self._identify_interaction_patterns(interaction_graph),
                "timestamp": self._get_timestamp()
            }
            
            logger.info(f"Network analysis completed: complexity score {complexity_score:.2f}")
            return network_analysis
            
        except Exception as e:
            logger.error(f"Error in interaction network analysis: {str(e)}")
            return {
                "error": str(e),
                "medications_analyzed": medications,
                "analysis_status": "failed"
            }
            
    def _build_interaction_graph(self, medications: List[str]) -> Dict[str, Any]:
        """
        Build interaction graph from medication list
        """
        graph = {
            "nodes": [],
            "edges": [],
            "adjacency_matrix": {},
            "interaction_count": 0
        }
        
        # Add nodes (medications)
        for med in medications:
            node_data = {
                "id": med,
                "original_name": med,
                "profile": self.drug_profiles.get(med, {}),
                "interaction_count": 0,
                "risk_contribution": 0.0
            }
            graph["nodes"].append(node_data)
            graph["adjacency_matrix"][med] = {}
            
        # Add edges (interactions)
        for i, med1 in enumerate(medications):
            for j, med2 in enumerate(medications[i+1:], i+1):
                interaction = self._get_interaction_data(med1, med2)
                
                if interaction:
                    edge_data = {
                        "source": med1,
                        "target": med2,
                        "interaction_type": interaction.get("type", "unknown"),
                        "risk_level": interaction.get("risk_level", "LOW"),
                        "mechanism": interaction.get("mechanism", "unknown"),
                        "clinical_significance": interaction.get("clinical_significance", "Minor"),
                        "weight": self._calculate_interaction_weight(interaction)
                    }
                    
                    graph["edges"].append(edge_data)
                    graph["adjacency_matrix"][med1][med2] = edge_data
                    graph["adjacency_matrix"][med2][med1] = edge_data
                    graph["interaction_count"] += 1
                    
                    # Update node interaction counts
                    for node in graph["nodes"]:
                        if node["id"] in [med1, med2]:
                            node["interaction_count"] += 1
                            node["risk_contribution"] += edge_data["weight"]
                            
        return graph
        
    def _calculate_network_metrics(self, graph: Dict, medications: List[str]) -> Dict[str, Any]:
        """
        Calculate network topology metrics
        """
        num_nodes = len(medications)
        num_edges = graph["interaction_count"]
        
        # Basic metrics
        density = (2 * num_edges) / (num_nodes * (num_nodes - 1)) if num_nodes > 1 else 0
        
        # Node-specific metrics
        node_metrics = {}
        for node in graph["nodes"]:
            node_id = node["id"]
            degree = node["interaction_count"]
            centrality = degree / (num_nodes - 1) if num_nodes > 1 else 0
            
            node_metrics[node_id] = {
                "degree": degree,
                "centrality": centrality,
                "risk_contribution": node["risk_contribution"],
                "hub_score": self._calculate_hub_score(node, graph)
            }
            
        # Network-wide metrics
        avg_degree = sum(node["interaction_count"] for node in graph["nodes"]) / num_nodes if num_nodes > 0 else 0
        max_degree = max((node["interaction_count"] for node in graph["nodes"]), default=0)
        
        # Risk distribution
        risk_distribution = self._calculate_risk_distribution(graph)
        
        return {
            "node_count": num_nodes,
            "edge_count": num_edges,
            "network_density": density,
            "average_degree": avg_degree,
            "max_degree": max_degree,
            "node_metrics": node_metrics,
            "risk_distribution": risk_distribution,
            "connectivity_index": density * avg_degree
        }
        
    def _identify_critical_interactions(self, graph: Dict, medications: List[str]) -> Dict[str, Any]:
        """
        Identify critical interactions and risk clusters
        """
        critical_analysis = {
            "high_risk_nodes": [],
            "critical_edges": [],
            "risk_clusters": [],
            "interaction_hotspots": [],
            "bottleneck_medications": []
        }
        
        # Identify high-risk nodes (medications with many or severe interactions)
        for node in graph["nodes"]:
            if node["risk_contribution"] > 15.0 or node["interaction_count"] > 2:
                critical_analysis["high_risk_nodes"].append({
                    "medication": node["id"],
                    "risk_score": node["risk_contribution"],
                    "interaction_count": node["interaction_count"],
                    "criticality": "HIGH" if node["risk_contribution"] > 25.0 else "MODERATE"
                })
                
        # Identify critical edges (high-risk interactions)
        for edge in graph["edges"]:
            if edge["risk_level"] == "HIGH" or edge["weight"] > 8.0:
                critical_analysis["critical_edges"].append({
                    "interaction": f"{edge['source']} ↔ {edge['target']}",
                    "risk_level": edge["risk_level"],
                    "weight": edge["weight"],
                    "mechanism": edge["mechanism"],
                    "priority": "URGENT" if edge["weight"] > 10.0 else "HIGH"
                })
                
        # Identify risk clusters (groups of highly connected medications)
        risk_clusters = self._find_risk_clusters(graph, medications)
        critical_analysis["risk_clusters"] = risk_clusters
        
        # Identify bottleneck medications (removal would significantly reduce risk)
        bottlenecks = self._identify_bottlenecks(graph, medications)
        critical_analysis["bottleneck_medications"] = bottlenecks
        
        return critical_analysis
        
    def _calculate_complexity_score(self, network_metrics: Dict, critical_analysis: Dict) -> float:
        """
        Calculate overall network complexity score (0-100)
        """
        base_score = 0.0
        
        # Density contribution (0-30 points)
        density = network_metrics.get("network_density", 0.0)
        base_score += min(density * 60, 30)
        
        # Node risk contribution (0-40 points)
        high_risk_nodes = len(critical_analysis.get("high_risk_nodes", []))
        node_count = network_metrics.get("node_count", 1)
        risk_ratio = high_risk_nodes / node_count
        base_score += risk_ratio * 40
        
        # Critical edges contribution (0-30 points)
        critical_edges = len(critical_analysis.get("critical_edges", []))
        total_edges = network_metrics.get("edge_count", 0)
        if total_edges > 0:
            critical_ratio = critical_edges / total_edges
            base_score += critical_ratio * 30
        elif critical_edges > 0:
            base_score += 30  # All edges are critical
            
        return min(base_score, 100.0)
        
    def _assess_network_risk(self, complexity_score: float, critical_analysis: Dict) -> Dict[str, Any]:
        """
        Assess overall network risk level and provide classification
        """
        risk_level = "LOW"
        risk_factors = []
        
        # Determine risk level based on complexity score
        if complexity_score > 70:
            risk_level = "VERY_HIGH"
        elif complexity_score > 50:
            risk_level = "HIGH"
        elif complexity_score > 30:
            risk_level = "MODERATE"
        elif complexity_score > 10:
            risk_level = "LOW"
        else:
            risk_level = "MINIMAL"
            
        # Identify specific risk factors
        high_risk_nodes = critical_analysis.get("high_risk_nodes", [])
        critical_edges = critical_analysis.get("critical_edges", [])
        risk_clusters = critical_analysis.get("risk_clusters", [])
        
        if high_risk_nodes:
            risk_factors.append(f"{len(high_risk_nodes)} high-risk medications")
        if critical_edges:
            risk_factors.append(f"{len(critical_edges)} critical drug interactions")
        if risk_clusters:
            risk_factors.append(f"{len(risk_clusters)} interaction clusters")
            
        # Generate risk summary
        risk_summary = self._generate_risk_summary(risk_level, risk_factors, complexity_score)
        
        return {
            "overall_risk_level": risk_level,
            "complexity_score": complexity_score,
            "risk_factors": risk_factors,
            "risk_summary": risk_summary,
            "immediate_concerns": len([edge for edge in critical_edges if edge.get("priority") == "URGENT"]),
            "monitoring_required": len(high_risk_nodes) > 0 or len(critical_edges) > 0
        }
        
    def _generate_network_recommendations(self, graph: Dict, metrics: Dict, critical_analysis: Dict) -> List[Dict[str, Any]]:
        """
        Generate optimization recommendations based on network analysis
        """
        recommendations = []
        
        # Recommendations for high-risk medications
        high_risk_nodes = critical_analysis.get("high_risk_nodes", [])
        for node in high_risk_nodes:
            recommendations.append({
                "type": "NODE_OPTIMIZATION",
                "medication": node["medication"],
                "issue": f"High interaction burden (risk score: {node['risk_score']:.1f})",
                "recommendation": "Consider alternative with fewer interactions",
                "priority": node["criticality"],
                "impact": "Significant network risk reduction"
            })
            
        # Recommendations for critical interactions
        critical_edges = critical_analysis.get("critical_edges", [])
        for edge in critical_edges:
            recommendations.append({
                "type": "INTERACTION_MITIGATION",
                "interaction": edge["interaction"],
                "issue": f"Critical interaction ({edge['risk_level']} risk)",
                "recommendation": "Replace one medication or add monitoring",
                "priority": edge["priority"],
                "impact": "Direct interaction risk elimination"
            })
            
        # Recommendations for network simplification
        complexity_score = metrics.get("connectivity_index", 0)
        if complexity_score > 3.0:
            recommendations.append({
                "type": "NETWORK_SIMPLIFICATION",
                "medication": "Overall regimen",
                "issue": "High network complexity",
                "recommendation": "Consider therapeutic consolidation",
                "priority": "MODERATE",
                "impact": "Reduced overall interaction burden"
            })
            
        # Recommendations for bottleneck medications
        bottlenecks = critical_analysis.get("bottleneck_medications", [])
        for bottleneck in bottlenecks:
            recommendations.append({
                "type": "BOTTLENECK_RESOLUTION",
                "medication": bottleneck["medication"],
                "issue": "Central to multiple interactions",
                "recommendation": "Priority candidate for replacement",
                "priority": "HIGH",
                "impact": f"Would eliminate {bottleneck['interaction_reduction']} interactions"
            })
            
        return recommendations
        
    def _identify_interaction_patterns(self, graph: Dict) -> List[Dict[str, Any]]:
        """
        Identify common interaction patterns in the network
        """
        patterns = []
        
        # Star pattern (one medication interacting with many others)
        for node in graph["nodes"]:
            if node["interaction_count"] >= 3:
                patterns.append({
                    "pattern_type": "STAR",
                    "central_medication": node["id"],
                    "connected_medications": node["interaction_count"],
                    "risk_level": "HIGH" if node["risk_contribution"] > 20 else "MODERATE",
                    "description": f"{node['id']} is central to {node['interaction_count']} interactions"
                })
                
        # Chain pattern (sequential interactions)
        chains = self._find_interaction_chains(graph)
        for chain in chains:
            patterns.append({
                "pattern_type": "CHAIN",
                "medications": chain["medications"],
                "chain_length": len(chain["medications"]),
                "risk_level": chain["risk_level"],
                "description": f"Interaction chain: {' → '.join(chain['medications'])}"
            })
            
        # Cluster pattern (densely connected subgroups)
        clusters = self._find_dense_clusters(graph)
        for cluster in clusters:
            patterns.append({
                "pattern_type": "CLUSTER",
                "medications": cluster["medications"],
                "internal_connections": cluster["connection_count"],
                "risk_level": cluster["risk_level"],
                "description": f"Dense interaction cluster with {len(cluster['medications'])} medications"
            })
            
        return patterns
        
    def _get_interaction_data(self, drug1: str, drug2: str) -> Dict[str, Any]:
        """
        Get interaction data between two drugs from the interaction matrix
        """
        # Normalize drug names
        drug1_norm = drug1.lower().strip()
        drug2_norm = drug2.lower().strip()
        
        # Check interaction matrix
        interaction_key = tuple(sorted([drug1_norm, drug2_norm]))
        
        if interaction_key in self.interaction_matrix:
            return self.interaction_matrix[interaction_key]
            
        # Check for partial matches or known interaction patterns
        return self._infer_interaction_from_profiles(drug1_norm, drug2_norm)
        
    def _infer_interaction_from_profiles(self, drug1: str, drug2: str) -> Dict[str, Any]:
        """
        Infer potential interactions based on drug profiles
        """
        profile1 = self.drug_profiles.get(drug1, {})
        profile2 = self.drug_profiles.get(drug2, {})
        
        # Check for mechanism-based interactions
        mechanisms1 = profile1.get("mechanisms", [])
        mechanisms2 = profile2.get("mechanisms", [])
        
        # Check for metabolic pathway interactions
        metabolism1 = profile1.get("metabolism", [])
        metabolism2 = profile2.get("metabolism", [])
        
        # Look for overlapping mechanisms or pathways
        common_mechanisms = set(mechanisms1) & set(mechanisms2)
        common_metabolism = set(metabolism1) & set(metabolism2)
        
        if common_mechanisms or common_metabolism:
            return {
                "type": "mechanism_based",
                "risk_level": "LOW",
                "mechanism": list(common_mechanisms)[0] if common_mechanisms else list(common_metabolism)[0],
                "clinical_significance": "Monitor for additive effects",
                "confidence": "inferred"
            }
            
        return None
        
    def _calculate_interaction_weight(self, interaction: Dict) -> float:
        """
        Calculate numerical weight for an interaction based on risk level and type
        """
        base_weights = {
            "HIGH": 10.0,
            "MODERATE": 5.0,
            "LOW": 1.0
        }
        
        risk_level = interaction.get("risk_level", "LOW")
        base_weight = base_weights.get(risk_level, 1.0)
        
        # Adjust based on interaction type
        type_multipliers = {
            "bleeding_risk": 1.5,
            "toxicity_risk": 1.4,
            "efficacy_reduction": 1.2,
            "mechanism_based": 0.8
        }
        
        interaction_type = interaction.get("type", "unknown")
        multiplier = type_multipliers.get(interaction_type, 1.0)
        
        return base_weight * multiplier
        
    def _calculate_hub_score(self, node: Dict, graph: Dict) -> float:
        """
        Calculate hub score for a node (medication) in the network
        """
        degree = node["interaction_count"]
        risk_contribution = node["risk_contribution"]
        total_nodes = len(graph["nodes"])
        
        # Normalize degree centrality
        degree_centrality = degree / (total_nodes - 1) if total_nodes > 1 else 0
        
        # Weight by risk contribution
        hub_score = degree_centrality * (1 + risk_contribution / 10.0)
        
        return min(hub_score, 1.0)
        
    def _calculate_risk_distribution(self, graph: Dict) -> Dict[str, int]:
        """
        Calculate distribution of risk levels in the network
        """
        distribution = {"HIGH": 0, "MODERATE": 0, "LOW": 0}
        
        for edge in graph["edges"]:
            risk_level = edge.get("risk_level", "LOW")
            if risk_level in distribution:
                distribution[risk_level] += 1
                
        return distribution
        
    def _find_risk_clusters(self, graph: Dict, medications: List[str]) -> List[Dict[str, Any]]:
        """
        Find clusters of medications with high interaction density
        """
        clusters = []
        visited = set()
        
        for med in medications:
            if med in visited:
                continue
                
            cluster = self._explore_cluster(med, graph, visited)
            if len(cluster["medications"]) >= 2:  # At least 2 medications
                clusters.append(cluster)
                
        return clusters
        
    def _explore_cluster(self, start_med: str, graph: Dict, visited: set) -> Dict[str, Any]:
        """
        Explore a cluster starting from a medication
        """
        cluster_meds = []
        cluster_risk = 0.0
        stack = [start_med]
        
        while stack:
            current_med = stack.pop()
            if current_med in visited:
                continue
                
            visited.add(current_med)
            cluster_meds.append(current_med)
            
            # Find connected medications with significant interactions
            for edge in graph["edges"]:
                if edge["source"] == current_med and edge["weight"] > 3.0:
                    if edge["target"] not in visited:
                        stack.append(edge["target"])
                        cluster_risk += edge["weight"]
                elif edge["target"] == current_med and edge["weight"] > 3.0:
                    if edge["source"] not in visited:
                        stack.append(edge["source"])
                        cluster_risk += edge["weight"]
                        
        return {
            "medications": cluster_meds,
            "risk_score": cluster_risk,
            "risk_level": "HIGH" if cluster_risk > 15 else "MODERATE" if cluster_risk > 5 else "LOW"
        }
        
    def _identify_bottlenecks(self, graph: Dict, medications: List[str]) -> List[Dict[str, Any]]:
        """
        Identify medications that, if removed, would significantly reduce network complexity
        """
        bottlenecks = []
        
        for med in medications:
            # Calculate current interactions involving this medication
            med_interactions = [edge for edge in graph["edges"] if med in [edge["source"], edge["target"]]]
            interaction_count = len(med_interactions)
            risk_reduction = sum(edge["weight"] for edge in med_interactions)
            
            if interaction_count >= 2 and risk_reduction > 10.0:
                bottlenecks.append({
                    "medication": med,
                    "interaction_reduction": interaction_count,
                    "risk_reduction": risk_reduction,
                    "bottleneck_score": interaction_count * risk_reduction
                })
                
        # Sort by bottleneck score
        bottlenecks.sort(key=lambda x: x["bottleneck_score"], reverse=True)
        
        return bottlenecks
        
    def _find_interaction_chains(self, graph: Dict) -> List[Dict[str, Any]]:
        """
        Find chain patterns in interactions
        """
        chains = []
        visited_pairs = set()
        
        for edge in graph["edges"]:
            pair = (edge["source"], edge["target"])
            if pair in visited_pairs:
                continue
                
            chain = self._build_chain_from_edge(edge, graph, visited_pairs)
            if len(chain["medications"]) >= 3:  # At least 3 medications in chain
                chains.append(chain)
                
        return chains
        
    def _build_chain_from_edge(self, start_edge: Dict, graph: Dict, visited_pairs: set) -> Dict[str, Any]:
        """
        Build interaction chain starting from an edge
        """
        chain_meds = [start_edge["source"], start_edge["target"]]
        chain_risk = start_edge["weight"]
        visited_pairs.add((start_edge["source"], start_edge["target"]))
        
        # Try to extend the chain
        extended = True
        while extended:
            extended = False
            last_med = chain_meds[-1]
            
            for edge in graph["edges"]:
                pair = (edge["source"], edge["target"])
                if pair in visited_pairs:
                    continue
                    
                if edge["source"] == last_med and edge["target"] not in chain_meds:
                    chain_meds.append(edge["target"])
                    chain_risk += edge["weight"]
                    visited_pairs.add(pair)
                    extended = True
                    break
                elif edge["target"] == last_med and edge["source"] not in chain_meds:
                    chain_meds.append(edge["source"])
                    chain_risk += edge["weight"]
                    visited_pairs.add(pair)
                    extended = True
                    break
                    
        return {
            "medications": chain_meds,
            "risk_score": chain_risk,
            "risk_level": "HIGH" if chain_risk > 20 else "MODERATE" if chain_risk > 10 else "LOW"
        }
        
    def _find_dense_clusters(self, graph: Dict) -> List[Dict[str, Any]]:
        """
        Find densely connected clusters of medications
        """
        clusters = []
        nodes = graph["nodes"]
        
        # Simple clustering based on connection density
        for i, node1 in enumerate(nodes):
            for j, node2 in enumerate(nodes[i+1:], i+1):
                for k, node3 in enumerate(nodes[j+1:], j+1):
                    # Check if these three medications form a dense cluster
                    meds = [node1["id"], node2["id"], node3["id"]]
                    connections = self._count_connections_in_group(meds, graph)
                    
                    if connections >= 2:  # At least 2 connections in a 3-medication group
                        total_risk = sum(edge["weight"] for edge in graph["edges"] 
                                       if edge["source"] in meds and edge["target"] in meds)
                        
                        clusters.append({
                            "medications": meds,
                            "connection_count": connections,
                            "risk_score": total_risk,
                            "risk_level": "HIGH" if total_risk > 15 else "MODERATE"
                        })
                        
        return clusters
        
    def _count_connections_in_group(self, medications: List[str], graph: Dict) -> int:
        """
        Count connections within a group of medications
        """
        connections = 0
        for edge in graph["edges"]:
            if edge["source"] in medications and edge["target"] in medications:
                connections += 1
        return connections
        
    def _generate_risk_summary(self, risk_level: str, risk_factors: List[str], complexity_score: float) -> str:
        """
        Generate human-readable risk summary
        """
        risk_descriptions = {
            "VERY_HIGH": f"Very high interaction risk detected (complexity: {complexity_score:.1f}/100). Immediate intervention recommended.",
            "HIGH": f"High interaction risk identified (complexity: {complexity_score:.1f}/100). Review and optimization strongly recommended.",
            "MODERATE": f"Moderate interaction complexity (complexity: {complexity_score:.1f}/100). Consider optimization opportunities.",
            "LOW": f"Low interaction complexity (complexity: {complexity_score:.1f}/100). Current regimen appears manageable.",
            "MINIMAL": f"Minimal interaction risk (complexity: {complexity_score:.1f}/100). Current regimen is well-optimized."
        }
        
        base_summary = risk_descriptions.get(risk_level, "Unable to assess risk level.")
        
        if risk_factors:
            factor_summary = " Key concerns: " + ", ".join(risk_factors) + "."
            base_summary += factor_summary
            
        return base_summary
        
    def _get_timestamp(self) -> str:
        """
        Get current timestamp for analysis metadata
        """
        from datetime import datetime
        return datetime.now().isoformat()
        
    def _initialize_interaction_matrix(self) -> Dict[Tuple[str, str], Dict[str, Any]]:
        """
        Initialize the drug interaction matrix with known interactions
        """
        interactions = {}
        
        # High-risk interactions
        high_risk_pairs = [
            (("warfarin", "aspirin"), {
                "type": "bleeding_risk",
                "risk_level": "HIGH",
                "mechanism": "anticoagulant_synergy",
                "clinical_significance": "Major bleeding risk - avoid combination or monitor closely"
            }),
            (("simvastatin", "gemfibrozil"), {
                "type": "toxicity_risk",
                "risk_level": "HIGH", 
                "mechanism": "cyp_inhibition",
                "clinical_significance": "Severe myopathy risk - contraindicated"
            }),
            (("digoxin", "amiodarone"), {
                "type": "toxicity_risk",
                "risk_level": "HIGH",
                "mechanism": "p_glycoprotein_inhibition",
                "clinical_significance": "Digoxin toxicity - reduce digoxin dose by 50%"
            }),
            (("metformin", "contrast_dye"), {
                "type": "lactic_acidosis",
                "risk_level": "HIGH",
                "mechanism": "renal_impairment",
                "clinical_significance": "Lactic acidosis risk - discontinue metformin before contrast"
            })
        ]
        
        # Moderate-risk interactions  
        moderate_risk_pairs = [
            (("lisinopril", "potassium"), {
                "type": "hyperkalemia",
                "risk_level": "MODERATE",
                "mechanism": "potassium_retention",
                "clinical_significance": "Monitor potassium levels"
            }),
            (("atorvastatin", "amlodipine"), {
                "type": "increased_exposure",
                "risk_level": "MODERATE",
                "mechanism": "cyp3a4_inhibition", 
                "clinical_significance": "Increased statin exposure - monitor for myopathy"
            }),
            (("furosemide", "digoxin"), {
                "type": "electrolyte_mediated",
                "risk_level": "MODERATE",
                "mechanism": "hypokalemia_induced_toxicity",
                "clinical_significance": "Monitor potassium and digoxin levels"
            }),
            (("warfarin", "amiodarone"), {
                "type": "anticoagulation_enhancement",
                "risk_level": "MODERATE",
                "mechanism": "cyp_inhibition",
                "clinical_significance": "Increased warfarin effect - reduce dose and monitor INR"
            })
        ]
        
        # Low-risk interactions
        low_risk_pairs = [
            (("metformin", "furosemide"), {
                "type": "efficacy_reduction",
                "risk_level": "LOW",
                "mechanism": "glucose_metabolism",
                "clinical_significance": "Potential reduction in metformin effectiveness"
            }),
            (("lisinopril", "hydrochlorothiazide"), {
                "type": "synergistic_benefit",
                "risk_level": "LOW",
                "mechanism": "complementary_mechanisms",
                "clinical_significance": "Beneficial combination for hypertension"
            })
        ]
        
        # Add all interactions to the matrix
        for pair_data, interaction_info in high_risk_pairs + moderate_risk_pairs + low_risk_pairs:
            interactions[pair_data] = interaction_info
            
        return interactions
        
    def _initialize_drug_profiles(self) -> Dict[str, Dict[str, Any]]:
        """
        Initialize drug profiles for mechanism-based interaction analysis
        """
        return {
            "warfarin": {
                "mechanisms": ["anticoagulation", "vitamin_k_antagonism"],
                "metabolism": ["cyp2c9", "cyp1a2", "cyp3a4"],
                "therapeutic_class": "anticoagulant"
            },
            "aspirin": {
                "mechanisms": ["cox_inhibition", "platelet_inhibition"],
                "metabolism": ["hydrolysis"],
                "therapeutic_class": "nsaid"
            },
            "simvastatin": {
                "mechanisms": ["hmg_coa_inhibition"],
                "metabolism": ["cyp3a4"],
                "therapeutic_class": "statin"
            },
            "atorvastatin": {
                "mechanisms": ["hmg_coa_inhibition"],
                "metabolism": ["cyp3a4"],
                "therapeutic_class": "statin"
            },
            "digoxin": {
                "mechanisms": ["na_k_atpase_inhibition"],
                "metabolism": ["p_glycoprotein"],
                "therapeutic_class": "cardiac_glycoside"
            },
            "amiodarone": {
                "mechanisms": ["potassium_channel_blocking", "multiple_channels"],
                "metabolism": ["cyp3a4", "cyp2c8"],
                "therapeutic_class": "antiarrhythmic"
            },
            "metformin": {
                "mechanisms": ["glucose_production_inhibition"],
                "metabolism": ["minimal"],
                "therapeutic_class": "biguanide"
            },
            "lisinopril": {
                "mechanisms": ["ace_inhibition"],
                "metabolism": ["renal_elimination"],
                "therapeutic_class": "ace_inhibitor"
            },
            "furosemide": {
                "mechanisms": ["na_k_cl_inhibition"],
                "metabolism": ["minimal"],
                "therapeutic_class": "loop_diuretic"
            }
        }
