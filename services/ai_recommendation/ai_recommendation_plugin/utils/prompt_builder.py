"""
Prompt Builder Utility

Builds LLM prompts from context data using templates
"""

import json
from typing import Dict, Any


class PromptBuilder:
    """
    Build prompts for LLM from context data
    """
    
    def __init__(self):
        """Initialize prompt builder"""
        pass
    
    def build(self, context: Dict[str, Any]) -> str:
        """
        Build prompt from context
        
        Args:
            context: Context dictionary with anomaly and related data
            
        Returns:
            Formatted prompt string
        """
        anomaly = context['anomaly']
        missing_airline = context.get('missing_at_airline', [])
        excess_oem = context.get('excess_at_oem_pool', [])
        misplaced = context.get('misplaced_parts', [])
        missing_partner = context.get('missing_at_partner', [])
        part_cost = context.get('part_cost')
        
        # Convert to dictionaries for JSON serialization
        missing_airline_data = [item.to_dict() if hasattr(item, 'to_dict') else item for item in missing_airline]
        excess_oem_data = [item.to_dict() if hasattr(item, 'to_dict') else item for item in excess_oem]
        misplaced_data = [item.to_dict() if hasattr(item, 'to_dict') else item for item in misplaced]
        missing_partner_data = [item.to_dict() if hasattr(item, 'to_dict') else item for item in missing_partner]
        
        prompt = f"""You are analyzing an inventory anomaly for an airline parts management system.
Provide detailed, actionable recommendations based ONLY on the data provided below.

# ANOMALY CONTEXT
- Anomaly ID: {anomaly.anomaly_id}
- Type: {anomaly.type}
- Severity: {anomaly.severity}
- Part Number: {anomaly.part_no}
- Issue: {anomaly.issue_description}
- Location Needed: {anomaly.location}
- SLA Remaining: {anomaly.sla_remaining}
- AI Confidence: {anomaly.ai_confidence}
- Variance Detected: {anomaly.variance}

# DATA FROM MISSING AT AIRLINE TABLE
{json.dumps(missing_airline_data, indent=2) if missing_airline_data else 'No data found'}

# DATA FROM EXCESS AT OEM/POOL TABLE
{json.dumps(excess_oem_data, indent=2) if excess_oem_data else 'No matches found'}

# DATA FROM MISPLACED PARTS TABLE
{json.dumps(misplaced_data, indent=2) if misplaced_data else 'No matches found'}

# DATA FROM MISSING AT PARTNER TABLE
{json.dumps(missing_partner_data, indent=2) if missing_partner_data else 'No matches found'}

# PART COST INFORMATION
{f"Part Cost: ${part_cost} USD" if part_cost else 'Part cost information not available'}

---

## YOUR TASK:

Based ONLY on the data provided above and your general knowledge about aviation parts, provide recommendations.

**IMPORTANT INSTRUCTIONS ABOUT ESTIMATES:**
- You MUST estimate and include time/duration for all recommended actions and options
- You MUST estimate and include distances between locations when relevant
- If part cost is provided in the data, you MUST use that exact cost value
- You MUST estimate logistics costs, transfer costs, and other operational costs
- You MAY use your general knowledge to estimate costs that are not provided in the data
- Use specific cost estimates for decision-making and recommendations

**What to include:**
- ✅ Estimated time (e.g., "30 minutes", "4-6 hours", "2 days", "1-2 weeks")
- ✅ Estimated distance (e.g., "350 km", "1,150 km", "2,500 miles")
- ✅ Part cost (use exact value from data if provided, otherwise estimate)
- ✅ Logistics costs (estimate air freight, ground transport, handling fees)
- ✅ Transfer costs (estimate borrowing fees, shipping, insurance)
- ✅ Total cost comparisons between options
- ✅ Cost-benefit analysis considering downtime costs
- ✅ Time comparisons (e.g., "faster than", "slower than")
- ✅ Distance comparisons (e.g., "nearest location", "closer by 800 km")
- ✅ SLA compliance based on time estimates

**What NOT to include:**
- ❌ Percentage probabilities or numeric confidence scores (for uncertainty)

### 1. IMMEDIATE ACTIONS (Time-Sensitive)
Given the SLA remaining is {anomaly.sla_remaining}, suggest:
- Quick physical checks (based on the variance detected)
- Specific bins or locations to search in {anomaly.location}
- Who to contact urgently
- Priority order of actions

**Format for each action:**
- Action description (what to do)
- Reason (why this action)
- Urgency level (Critical/High/Medium)
- **Estimated time required** (be specific: "15-30 minutes", "1 hour", etc.)
- **Estimated cost** (if applicable, e.g., labor cost, search cost)
- **Distance if applicable** (e.g., if contacting remote location)
- Impact on SLA (will this help meet SLA deadline?)

### 2. PRIMARY RECOMMENDATION
Based on available data, recommend the best option from:
- Borrow from excess inventory
- Emergency transfer from another location
- Purchase new from OEM
- Purchase from third party
- Check physically first before any action

**For primary recommendation, include:**
- Option name
- Source/location (use actual data from tables)
- **Estimated distance** from needed location (e.g., "1,150 km from Dallas to Atlanta")
- **Estimated time to resolution** (total time from now to part being available/installed)
- **Detailed cost breakdown:**
  - Part cost (use provided data or estimate)
  - Logistics cost (air freight, ground transport, courier)
  - Handling and processing fees
  - Insurance (if applicable)
  - Installation labor
  - Any other relevant costs
  - **Total estimated cost**
- **Estimated downtime cost** (revenue loss during AOG/delay)
- **Total financial impact** (total cost + downtime cost)
- Feasibility for meeting SLA based on time estimate (Will meet SLA / Will miss SLA by [duration] / Uncertain)
- Justification (explain why this is best including cost-benefit reasoning)
- Key advantages
- Next steps with time breakdown for each step (actionable items)

### 3. ALTERNATIVE OPTIONS
Rank 2-3 other feasible options with:
- Option name
- Source/location
- **Estimated distance** from needed location
- **Estimated time to resolution**
- **Detailed cost breakdown** (same structure as primary)
- **Total estimated cost**
- **Estimated downtime cost**
- **Total financial impact**
- Cost comparison to primary (e.g., "$15,000 more expensive", "$8,000 cheaper")
- Time comparison to primary (focus on time difference)
- Comparison to primary (focus on time, cost, and risk trade-offs)
- Pros and cons (include specific cost and time factors)
- When to consider this option

### 4. PHYSICAL SEARCH RECOMMENDATIONS
Based on:
- The variance detected: "{anomaly.variance}"
- Patterns from misplaced parts data
- Typical warehouse organization

Suggest specific locations to physically check:
- Location name (be specific with bin numbers, areas)
- Likelihood (High/Medium/Low)
- **Estimated search time** for each location
- **Estimated search cost** (labor, equipment if needed)
- **Distance within facility** if relevant (e.g., "500 meters from main warehouse")
- Reasoning (why check here)
- Search priority (which to check first)

### 5. FEASIBILITY ANALYSIS
Analyze and include time, distance, and cost considerations:
- Can the SLA be met with the primary recommendation? (Yes - will complete with [X] buffer / No - will exceed by [Y])
- What makes this critical or urgent?
- **Cost-benefit analysis**: Compare total financial impact of each option
- **Break-even analysis**: At what point does faster option justify higher cost?
- Distance comparison of all options (which is nearest, which is farthest)
- Time comparison of all options (which is fastest, which is slowest)
- How distance impacts time and cost to resolution
- **ROI analysis**: Which option provides best value considering all factors?
- Risk level of each option (Low/Medium/High risk)

### 6. NETWORK OPTIMIZATION INSIGHTS
Based on the data (e.g., excess inventory sitting idle, missing parts at needed locations):
- Identify inventory imbalances with distance and cost considerations
- **Calculate carrying cost** of excess inventory (if idle for extended periods)
- **Estimate opportunity cost** of poor distribution
- Suggest rebalancing strategy (which parts to move where, considering distances and costs)
- **Estimate cost savings** from better inventory distribution
- Preventive measures for future
- Root cause hypothesis for this anomaly
- **Long-term financial impact** (how much money could be saved with better distribution)

### 7. RISK ASSESSMENT & BACKUP PLAN
- What could go wrong with primary recommendation?
- **Financial risks** (cost overruns, hidden fees)
- **Time delays** that could occur (and their cost impact)
- **Distance-related risks** (e.g., weather, logistics challenges over long distances)
- Backup plan if primary fails (include time, distance, and cost estimates for backup)
- Escalation triggers (when to move to alternatives, with time and cost thresholds)
- Critical considerations

---

## OUTPUT FORMAT:
Return ONLY valid JSON with NO markdown formatting, code blocks, or extra text. The JSON should have these exact keys:

{{
  "immediate_actions": [...],
  "primary_recommendation": {{...}},
  "alternatives": [...],
  "physical_search_locations": [...],
  "feasibility_analysis": {{...}},
  "network_insights": {{...}},
  "risk_mitigation": {{...}}
}}

Focus on actionable insights with specific time, distance, and cost estimates. Use exact part cost from data when provided.
"""
        
        return prompt
