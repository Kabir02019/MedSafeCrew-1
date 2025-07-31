// API types matching the backend models
export interface MedicationRequest {
  medications: string[];
  allergies: string[];
  age?: number;
  weight?: number;
  medical_conditions?: string[];
}

export interface MedicationResponse {
  status: string;
  report: string;
  techReport: string;
  session_id: string;
}

export interface AnalysisResult {
  interactions: DrugInteraction[];
  alternatives: AlternativeRecommendation[];
  allergies: AllergyWarning[];
  coverage: CoverageInfo[];
  costs: CostEstimate[];
  summary: string;
}

export interface DrugInteraction {
  drug1: string;
  drug2: string;
  severity: 'mild' | 'moderate' | 'severe';
  description: string;
  recommendation: string;
}

export interface AlternativeRecommendation {
  original: string;
  alternative: string;
  reason: string;
  effectiveness: string;
  safety_improvement: string;
}

export interface AllergyWarning {
  medication: string;
  allergy: string;
  severity: 'low' | 'moderate' | 'high';
  cross_sensitivity: boolean;
  recommendation: string;
}

export interface CoverageInfo {
  medication: string;
  covered: boolean;
  tier: number;
  copay: number;
  prior_auth_required: boolean;
  formulary_alternatives: string[];
}

export interface CostEstimate {
  medication: string;
  brand_cost: number;
  generic_cost: number;
  insurance_cost: number;
  savings_potential: number;
  cost_category: 'low' | 'moderate' | 'high';
}