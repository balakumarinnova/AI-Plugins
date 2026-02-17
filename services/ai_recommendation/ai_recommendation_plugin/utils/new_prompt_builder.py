"""
New Prompt Builder for Updated JSON Input Format

Builds optimized LLM prompts from the new JSON structure with alias and alternative parts
"""

import json
from typing import Dict, Any, List


class NewPromptBuilder:
    """
    Build prompts for LLM from new JSON input format
    Optimized for reduced latency and better handling of alias/alternative parts
    """
    
    def __init__(self):
        """Initialize prompt builder"""
        pass
    
    def build(self, input_data: Dict[str, Any]) -> str:
        """
        Build prompt from new JSON input format
        
        Args:
            input_data: Complete JSON input with anomaly, alias parts, and alternative parts
            
        Returns:
            Formatted prompt string (optimized for speed)
        """
        # Extract main sections
        anomaly_id = input_data['anomaly_id']
        part_no = input_data['part_no']
        anomaly_type = input_data['type']
        severity = input_data['severity']
        description = input_data['description']
        location = input_data['location']
        sla_remaining = input_data['sla_remaining']
        forecast_7d = input_data['forecast_7_day_qty']
        forecast_30d = input_data['forecast_30_day_qty']
        current_stock = input_data['current_stock_available']
        
        anomaly_details = input_data['anomaly_details']
        alias_parts = input_data.get('alias_parts', [])
        alternative_parts = input_data.get('alternative_parts', [])
        alias_parts_data = input_data.get('alias_parts_data', [])
        alternative_parts_data = input_data.get('alternative_parts_data', [])
        
        # Build optimized prompt
        prompt = f"""Analyze this inventory anomaly and provide actionable recommendations.

# ANOMALY OVERVIEW
- ID: {anomaly_id}
- Part: {part_no}
- Type: {anomaly_type}
- Severity: {severity}
- Description: {description}
- Location: {location}
- SLA Remaining: {sla_remaining}
- Forecast (7d/30d): {forecast_7d}/{forecast_30d} units
- Current Stock: {current_stock} units

# ANOMALY DETAILS
{json.dumps(anomaly_details, indent=2)}

# ALIAS PARTS (Same Physical Part, Different Part Numbers)
{self._format_alias_parts(alias_parts, alias_parts_data)}

# ALTERNATIVE PARTS (Different Parts That Can Replace)
{self._format_alternative_parts(alternative_parts, alternative_parts_data)}

---

## INSTRUCTIONS:

You MUST analyze ALL available options including:
1. **Primary part** ({part_no}) - check anomaly details above
2. **Alias parts** ({len(alias_parts)} found) - SAME physical part, different numbers - CHECK THESE FIRST
3. **Alternative parts** ({len(alternative_parts)} found) - different parts that can replace

### CRITICAL: How to Handle Alias vs Alternative Parts

**ALIAS PARTS** (Priority 1 - Check First):
- These are the EXACT SAME physical part as {part_no}
- Just different part numbers in the system (e.g., manufacturer codes, legacy numbers)
- 100% compatible, no certification needed
- Should be your FIRST recommendation if available nearby
- Example: If alias part found 300km away vs primary part 1000km away, recommend alias part

**ALTERNATIVE PARTS** (Priority 2 - Backup Options):
- These are DIFFERENT physical parts that can functionally replace {part_no}
- May have compatibility requirements, certification needs, or cost differences
- Use as backup when primary/alias parts not available or too far
- Clearly state any trade-offs (cost, certification time, compatibility)

### OUTPUT REQUIREMENTS:

Provide recommendations in this JSON structure (NO markdown, NO code blocks):

{{
  "immediate_actions": [
    {{
      "action": "string",
      "reason": "string",
      "urgency": "Critical|High|Medium",
      "estimated_time": "string (e.g., '15-30 minutes')",
      "estimated_cost": "string (e.g., '$100')",
      "estimated_distance": "string (e.g., '500 meters' or 'N/A')",
      "sla_impact": "string",
      "specific_locations": ["location1", "location2"]
    }}
  ],
  "primary_recommendation": {{
    "option": "string (clearly state if using alias part, alternative part, or primary part)",
    "source": "string (location and details)",
    "part_type": "primary|alias|alternative",
    "part_no_used": "string (which part number)",
    "estimated_distance": "string (km or miles)",
    "estimated_time_to_resolution": "string",
    "cost_breakdown": {{
      "part_cost": "string",
      "logistics_cost": "string",
      "handling_fees": "string",
      "insurance": "string",
      "installation_labor": "string",
      "other_costs": "string",
      "total_cost": "string"
    }},
    "estimated_downtime_cost": "string",
    "total_financial_impact": "string",
    "sla_feasible": "string",
    "justification": "string (explain why this option - mention if alias part provides advantage)",
    "key_advantages": ["advantage1", "advantage2"],
    "next_steps": [
      {{
        "step": "string",
        "estimated_duration": "string",
        "estimated_cost": "string"
      }}
    ]
  }},
  "alternatives": [
    {{
      "rank": 2,
      "option": "string",
      "part_type": "primary|alias|alternative",
      "part_no_used": "string",
      "source": "string",
      "estimated_distance": "string",
      "estimated_time_to_resolution": "string",
      "cost_breakdown": {{}},
      "estimated_downtime_cost": "string",
      "total_financial_impact": "string",
      "cost_comparison_to_primary": "string",
      "distance_comparison_to_primary": "string",
      "time_comparison_to_primary": "string",
      "comparison_to_primary": "string",
      "pros": ["pro1", "pro2"],
      "cons": ["con1", "con2"],
      "when_to_use": "string"
    }}
  ],
  "physical_search_locations": [
    {{
      "location": "string",
      "likelihood": "High|Medium|Low",
      "estimated_search_time": "string",
      "estimated_search_cost": "string",
      "estimated_distance_within_facility": "string",
      "reason": "string",
      "priority": 1
    }}
  ],
  "feasibility_analysis": {{
    "sla_compliance_assessment": "string",
    "cost_benefit_analysis": "string",
    "break_even_analysis": "string",
    "distance_comparison": "string",
    "time_comparison": "string",
    "distance_time_cost_relationship": "string",
    "roi_analysis": "string",
    "criticality_factors": ["factor1", "factor2"],
    "risk_comparison": {{
      "primary_option_risk": "string",
      "alternative_risks": "string",
      "financial_risk_factors": ["risk1"],
      "time_risk_factors": ["risk1"],
      "distance_risk_factors": ["risk1"]
    }}
  }},
  "network_insights": {{
    "inventory_imbalance_detected": "string",
    "carrying_cost_analysis": "string",
    "opportunity_cost": "string",
    "recommended_rebalancing": "string",
    "estimated_rebalancing_cost": "string",
    "estimated_annual_savings": "string",
    "preventive_measures": ["measure1"],
    "root_cause_hypothesis": "string",
    "long_term_time_savings": "string",
    "long_term_distance_optimization": "string",
    "long_term_financial_impact": "string"
  }},
  "risk_mitigation": {{
    "primary_risks": ["risk1"],
    "financial_risks": ["risk1"],
    "potential_cost_overruns": ["overrun1"],
    "potential_time_delays": ["delay1"],
    "distance_related_risks": ["risk1"],
    "backup_plan": "string",
    "backup_estimated_time": "string",
    "backup_estimated_cost": "string",
    "backup_estimated_distance": "string",
    "backup_total_financial_impact": "string",
    "escalation_triggers": ["trigger1"],
    "critical_considerations": ["consideration1"]
  }}
}}

### KEY REMINDERS:
- Prioritize alias parts if available - they're the SAME part
- Clearly label which type of part you're recommending (primary/alias/alternative)
- Include specific time, distance, and cost estimates for ALL options
- Consider forecast demand ({forecast_7d} units in 7 days, {forecast_30d} in 30 days)
- SLA is critical: {sla_remaining} remaining
- Return ONLY valid JSON, no markdown formatting
"""
        
        return prompt
    
    def _format_alias_parts(self, alias_parts: List[str], alias_parts_data: List[Dict[str, Any]]) -> str:
        """Format alias parts section"""
        if not alias_parts:
            return "No alias parts found in master data."
        
        if not alias_parts_data:
            return f"Alias part numbers: {', '.join(alias_parts)}\n(No inventory data available for alias parts)"
        
        output = f"Found {len(alias_parts)} alias part number(s): {', '.join(alias_parts)}\n\n"
        output += "**IMPORTANT: These are the SAME physical part, just different part numbers. Check these locations FIRST.**\n\n"
        
        for part_data in alias_parts_data:
            output += f"### Alias Part: {part_data.get('part_no', 'Unknown')}\n"
            output += f"- Type: {part_data.get('type', 'Unknown')}\n"
            output += f"- Location: {part_data.get('location', 'Unknown')}\n"
            output += f"- Stock: {part_data.get('current_stock_available', 0)} units\n"
            output += f"- Details: {json.dumps(part_data.get('details', {}), indent=2)}\n\n"
        
        return output
    
    def _format_alternative_parts(self, alternative_parts: List[str], alternative_parts_data: List[Dict[str, Any]]) -> str:
        """Format alternative parts section"""
        if not alternative_parts:
            return "No alternative parts found in master data."
        
        if not alternative_parts_data:
            return f"Alternative part numbers: {', '.join(alternative_parts)}\n(No inventory data available for alternative parts)"
        
        output = f"Found {len(alternative_parts)} alternative part number(s): {', '.join(alternative_parts)}\n\n"
        output += "**NOTE: These are DIFFERENT parts that can replace the primary part. Use as backup options.**\n\n"
        
        for part_data in alternative_parts_data:
            output += f"### Alternative Part: {part_data.get('part_no', 'Unknown')}\n"
            output += f"- Type: {part_data.get('type', 'Unknown')}\n"
            output += f"- Location: {part_data.get('location', 'Unknown')}\n"
            output += f"- Stock: {part_data.get('current_stock_available', 0)} units\n"
            output += f"- Details: {json.dumps(part_data.get('details', {}), indent=2)}\n\n"
        
        return output
