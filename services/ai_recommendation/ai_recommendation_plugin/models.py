"""
Data models for AI Recommendation Plugin
"""

from dataclasses import dataclass, asdict
from typing import Optional, List, Dict, Any
from datetime import datetime


@dataclass
class Anomaly:
    """Detected anomaly model"""
    anomaly_id: str
    type: str
    severity: str
    part_no: str
    issue_description: str
    location: str
    sla_remaining: str
    ai_confidence: str
    variance: str
    
    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)


@dataclass
class MissingAtAirline:
    """Missing at airline table model"""
    part_no: str
    description: str
    owner: str
    expected_location: str
    current_location: str
    network_impact: str
    trust_level: str
    
    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)


@dataclass
class ExcessAtOEMPool:
    """Excess at OEM/Pool table model"""
    part_no: str
    description: str
    owner: str
    location: str
    qty: int
    days_no_movement: int
    trust_level: str
    
    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)


@dataclass
class MisplacedParts:
    """Misplaced parts table model"""
    part_no: str
    description: str
    owner: str
    expected_location: str
    actual_location: str
    qty: int
    impact: str
    last_movement: str
    suggested_action: str
    trust_level: str
    
    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)


@dataclass
class MissingAtPartner:
    """Missing at partner table model"""
    part_no: str
    description: str
    owner: str
    expected_location: str
    current_location: str
    network_impact: str
    trust_level: str
    
    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)


@dataclass
class ImmediateAction:
    """Immediate action recommendation"""
    action: str
    reason: str
    urgency: str
    estimated_time: str
    estimated_cost: str
    estimated_distance: str
    sla_impact: str
    specific_locations: List[str]


@dataclass
class CostBreakdown:
    """Cost breakdown structure"""
    part_cost: str
    logistics_cost: str
    handling_fees: str
    insurance: str
    installation_labor: str
    other_costs: str
    total_cost: str


@dataclass
class NextStep:
    """Next step in recommendation"""
    step: str
    estimated_duration: str
    estimated_cost: str


@dataclass
class PrimaryRecommendation:
    """Primary recommendation structure"""
    option: str
    source: str
    estimated_distance: str
    estimated_time_to_resolution: str
    cost_breakdown: CostBreakdown
    estimated_downtime_cost: str
    total_financial_impact: str
    sla_feasible: str
    justification: str
    key_advantages: List[str]
    next_steps: List[NextStep]


@dataclass
class Alternative:
    """Alternative recommendation"""
    rank: int
    option: str
    source: str
    estimated_distance: str
    estimated_time_to_resolution: str
    cost_breakdown: CostBreakdown
    estimated_downtime_cost: str
    total_financial_impact: str
    cost_comparison_to_primary: str
    distance_comparison_to_primary: str
    time_comparison_to_primary: str
    comparison_to_primary: str
    pros: List[str]
    cons: List[str]
    when_to_use: str


@dataclass
class PhysicalSearchLocation:
    """Physical search location recommendation"""
    location: str
    likelihood: str
    estimated_search_time: str
    estimated_search_cost: str
    estimated_distance_within_facility: str
    reason: str
    priority: int


@dataclass
class RiskComparison:
    """Risk comparison structure"""
    primary_option_risk: str
    alternative_risks: str
    financial_risk_factors: List[str]
    time_risk_factors: List[str]
    distance_risk_factors: List[str]


@dataclass
class FeasibilityAnalysis:
    """Feasibility analysis structure"""
    sla_compliance_assessment: str
    cost_benefit_analysis: str
    break_even_analysis: str
    distance_comparison: str
    time_comparison: str
    distance_time_cost_relationship: str
    roi_analysis: str
    criticality_factors: List[str]
    risk_comparison: RiskComparison


@dataclass
class NetworkInsights:
    """Network optimization insights"""
    inventory_imbalance_detected: str
    carrying_cost_analysis: str
    opportunity_cost: str
    recommended_rebalancing: str
    estimated_rebalancing_cost: str
    estimated_annual_savings: str
    preventive_measures: List[str]
    root_cause_hypothesis: str
    long_term_time_savings: str
    long_term_distance_optimization: str
    long_term_financial_impact: str


@dataclass
class RiskMitigation:
    """Risk mitigation structure"""
    primary_risks: List[str]
    financial_risks: List[str]
    potential_cost_overruns: List[str]
    potential_time_delays: List[str]
    distance_related_risks: List[str]
    backup_plan: str
    backup_estimated_time: str
    backup_estimated_cost: str
    backup_estimated_distance: str
    backup_total_financial_impact: str
    escalation_triggers: List[str]
    critical_considerations: List[str]


@dataclass
class Recommendation:
    """Complete recommendation structure"""
    anomaly_id: str
    generated_at: str
    immediate_actions: List[ImmediateAction]
    primary_recommendation: PrimaryRecommendation
    alternatives: List[Alternative]
    physical_search_locations: List[PhysicalSearchLocation]
    feasibility_analysis: FeasibilityAnalysis
    network_insights: NetworkInsights
    risk_mitigation: RiskMitigation
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary for JSON serialization"""
        return {
            'anomaly_id': self.anomaly_id,
            'generated_at': self.generated_at,
            'immediate_actions': [asdict(a) for a in self.immediate_actions],
            'primary_recommendation': asdict(self.primary_recommendation),
            'alternatives': [asdict(a) for a in self.alternatives],
            'physical_search_locations': [asdict(p) for p in self.physical_search_locations],
            'feasibility_analysis': asdict(self.feasibility_analysis),
            'network_insights': asdict(self.network_insights),
            'risk_mitigation': asdict(self.risk_mitigation)
        }
