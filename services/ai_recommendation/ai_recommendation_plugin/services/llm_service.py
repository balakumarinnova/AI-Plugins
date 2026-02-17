"""
LLM Service for AI Recommendation Plugin

Supports Azure OpenAI and Google Gemini for generating recommendations
"""

import json
import logging
from typing import Dict, Any, Optional
from ..config import Config

logger = logging.getLogger(__name__)


class LLMService:
    """
    Service for interacting with LLM providers
    """
    
    def __init__(self, config: Config):
        """
        Initialize LLM service
        
        Args:
            config: Configuration object
        """
        self.config = config
        self.provider = config.llm.provider
        self.client = None
        
        # Initialize the appropriate client
        if self.provider == "azure_openai":
            self._init_azure_openai()
        elif self.provider == "gemini":
            self._init_gemini()
        else:
            raise ValueError(f"Unsupported LLM provider: {self.provider}")
    
    def _init_azure_openai(self):
        """Initialize Azure OpenAI client"""
        try:
            from openai import AzureOpenAI
            
            self.client = AzureOpenAI(
                api_key=self.config.llm.api_key,
                api_version="2024-02-15-preview",
                azure_endpoint=self.config.llm.endpoint
            )
            logger.info("Azure OpenAI client initialized")
        except ImportError:
            raise ImportError("openai package not installed. Run: pip install openai")
        except Exception as e:
            raise Exception(f"Failed to initialize Azure OpenAI: {str(e)}")
    
    def _init_gemini(self):
        """Initialize Google Gemini client"""
        try:
            import google.generativeai as genai
            
            genai.configure(api_key=self.config.llm.api_key)
            self.client = genai.GenerativeModel(self.config.llm.model)
            logger.info("Google Gemini client initialized")
        except ImportError:
            raise ImportError("google-generativeai package not installed. Run: pip install google-generativeai")
        except Exception as e:
            raise Exception(f"Failed to initialize Gemini: {str(e)}")
    
    def generate_recommendations(self, context: Dict[str, Any]) -> Dict[str, Any]:
        """
        Generate recommendations using LLM
        
        Args:
            context: Context data including anomaly and related records
            
        Returns:
            Parsed recommendation JSON
        """
        # Build the prompt
        prompt = self._build_prompt(context)
        
        # Call the appropriate LLM
        if self.provider == "azure_openai":
            response = self._call_azure_openai(prompt)
        elif self.provider == "gemini":
            response = self._call_gemini(prompt)
        else:
            raise ValueError(f"Unsupported provider: {self.provider}")
        
        # Parse and validate response
        try:
            recommendations = json.loads(response)
            return recommendations
        except json.JSONDecodeError as e:
            logger.error(f"Failed to parse LLM response as JSON: {str(e)}")
            logger.error(f"Response: {response}")
            raise ValueError("LLM did not return valid JSON")
    
    def _call_azure_openai(self, prompt: str) -> str:
        """Call Azure OpenAI API"""
        try:
            response = self.client.chat.completions.create(
                model=self.config.llm.model,
                messages=[
                    {
                        "role": "system",
                        "content": self._get_system_prompt()
                    },
                    {
                        "role": "user",
                        "content": prompt
                    }
                ],
                response_format={"type": "json_object"},
                temperature=self.config.llm.temperature,
                max_tokens=self.config.llm.max_tokens,
                timeout=self.config.llm.timeout
            )
            
            return response.choices[0].message.content
        except Exception as e:
            logger.error(f"Azure OpenAI API call failed: {str(e)}")
            raise
    
    def _call_gemini(self, prompt: str) -> str:
        """Call Google Gemini API"""
        try:
            full_prompt = f"{self._get_system_prompt()}\n\n{prompt}"
            
            response = self.client.generate_content(
                full_prompt,
                generation_config={
                    "temperature": self.config.llm.temperature,
                    "max_output_tokens": self.config.llm.max_tokens,
                }
            )
            
            return response.text
        except Exception as e:
            logger.error(f"Gemini API call failed: {str(e)}")
            raise
    
    def _get_system_prompt(self) -> str:
        """Get system prompt for LLM"""
        return """You are an expert AI assistant for airline inventory management with deep knowledge of:
- Aviation parts and their typical costs
- Airline operations and AOG situations
- Logistics and supply chain optimization
- Inventory management best practices
- Aviation industry standards and SLA requirements

Your role is to analyze inventory anomalies and provide actionable, cost-effective recommendations that minimize downtime and optimize inventory distribution.

You MUST return your response as valid JSON only, with no markdown formatting or additional text."""
    
    def _build_prompt(self, context: Dict[str, Any]) -> str:
        """
        Build prompt from context data
        
        Args:
            context: Context dictionary with anomaly and related data
            
        Returns:
            Formatted prompt string
        """
        from ..utils.prompt_builder import PromptBuilder
        
        builder = PromptBuilder()
        return builder.build(context)


class MockLLMService(LLMService):
    """
    Mock LLM service for testing without API calls
    """
    
    def __init__(self, config: Config):
        """Initialize mock service without actual LLM client"""
        self.config = config
        self.provider = "mock"
        self.client = None
    
    def generate_recommendations(self, context: Dict[str, Any]) -> Dict[str, Any]:
        """Return mock recommendations"""
        anomaly = context['anomaly']
        
        return {
            "immediate_actions": [
                {
                    "action": "Contact Dallas DFW warehouse manager immediately",
                    "reason": "Ownership mismatch detected - part may be miscategorized in system",
                    "urgency": "Critical",
                    "estimated_time": "15-30 minutes",
                    "estimated_cost": "$75 labor cost",
                    "estimated_distance": "N/A - phone call",
                    "sla_impact": "Critical - only 2h 45m remaining",
                    "specific_locations": ["Main Warehouse Bin A-12", "Quarantine Bin Q-05"]
                },
                {
                    "action": "Physical search in Quarantine area",
                    "reason": "Similar parts often misplaced in quarantine during inspections",
                    "urgency": "High",
                    "estimated_time": "30-45 minutes",
                    "estimated_cost": "$100 labor cost",
                    "estimated_distance": "500 meters from main warehouse",
                    "sla_impact": "Will help meet SLA if found",
                    "specific_locations": ["Quarantine Bin Q-05", "Quarantine Bin Q-06", "Inspection Area"]
                }
            ],
            "primary_recommendation": {
                "option": "Emergency borrow from Atlanta MRO excess inventory",
                "source": "Atlanta MRO - Partner Airline excess inventory (12 units available, 187 days idle)",
                "estimated_distance": "1,150 km from Dallas DFW to Atlanta",
                "estimated_time_to_resolution": "4-6 hours",
                "cost_breakdown": {
                    "part_cost": "$0 (borrowing arrangement)",
                    "logistics_cost": "$2,875 (emergency air freight)",
                    "handling_fees": "$350",
                    "insurance": "$200",
                    "installation_labor": "$800",
                    "other_costs": "$150 (documentation and processing)",
                    "total_cost": "$4,375"
                },
                "estimated_downtime_cost": "$18,000 (AOG situation - 1.8 hours estimated delay)",
                "total_financial_impact": "$22,375",
                "sla_feasible": "Will meet SLA with 1 hour buffer",
                "justification": "This is the fastest and most cost-effective option. Atlanta has 12 units sitting idle for 187 days, making this an ideal borrowing opportunity. Emergency air freight can deliver within 4-6 hours, meeting the SLA deadline with buffer time.",
                "key_advantages": [
                    "Fastest option - meets SLA deadline",
                    "No part purchase cost (borrowing)",
                    "Utilizes idle inventory (187 days no movement)",
                    "Strengthens partner relationship",
                    "Lowest total financial impact including downtime"
                ],
                "next_steps": [
                    {
                        "step": "Contact Atlanta MRO and confirm part availability",
                        "estimated_duration": "15 minutes",
                        "estimated_cost": "$0"
                    },
                    {
                        "step": "Arrange emergency air freight",
                        "estimated_duration": "30 minutes",
                        "estimated_cost": "$2,875"
                    },
                    {
                        "step": "Prepare receiving and installation team",
                        "estimated_duration": "1 hour",
                        "estimated_cost": "$150"
                    },
                    {
                        "step": "Transit time",
                        "estimated_duration": "2-3 hours",
                        "estimated_cost": "$0"
                    },
                    {
                        "step": "Installation and testing",
                        "estimated_duration": "1-2 hours",
                        "estimated_cost": "$800"
                    }
                ]
            },
            "alternatives": [
                {
                    "rank": 2,
                    "option": "Purchase new from OEM (Boeing)",
                    "source": "Boeing OEM direct purchase",
                    "estimated_distance": "N/A - direct shipping from Boeing facility",
                    "estimated_time_to_resolution": "2-3 days",
                    "cost_breakdown": {
                        "part_cost": "$45,250 (estimated for Radar Altimeter)",
                        "logistics_cost": "$850 (standard shipping)",
                        "handling_fees": "$350",
                        "insurance": "$225",
                        "installation_labor": "$800",
                        "other_costs": "$150",
                        "total_cost": "$47,625"
                    },
                    "estimated_downtime_cost": "$240,000 (10 hours AOG @ $24,000/hour)",
                    "total_financial_impact": "$287,625",
                    "cost_comparison_to_primary": "$265,250 more expensive",
                    "distance_comparison_to_primary": "Not applicable - different logistics model",
                    "time_comparison_to_primary": "Slower by 44-68 hours",
                    "comparison_to_primary": "Much more expensive and will miss SLA by 21+ hours",
                    "pros": [
                        "New part with full warranty",
                        "No borrowing obligations",
                        "Guaranteed availability"
                    ],
                    "cons": [
                        "Will miss SLA deadline by 21+ hours",
                        "Very expensive ($47,625 vs $4,375)",
                        "High downtime costs ($240,000)",
                        "Total impact 12.8x higher than primary option"
                    ],
                    "when_to_use": "Only if borrowing from Atlanta fails and no other options available"
                },
                {
                    "rank": 3,
                    "option": "Physical search first, then escalate if not found",
                    "source": "Dallas DFW warehouse - Quarantine and nearby bins",
                    "estimated_distance": "Within facility - 500 meters search radius",
                    "estimated_time_to_resolution": "1-2 hours (if found) or 5-7 hours (if not found, then borrow)",
                    "cost_breakdown": {
                        "part_cost": "$0 (if found in facility)",
                        "logistics_cost": "$0 (or $2,875 if escalate to borrowing)",
                        "handling_fees": "$0 (or $350 if escalate)",
                        "insurance": "$0 (or $200 if escalate)",
                        "installation_labor": "$800",
                        "other_costs": "$200 (search labor + processing)",
                        "total_cost": "$1,000 (if found) or $4,425 (if escalate)"
                    },
                    "estimated_downtime_cost": "$10,000 (1 hour) or $25,000 (2.5 hours if escalate)",
                    "total_financial_impact": "$11,000 (best case) or $29,425 (if escalate)",
                    "cost_comparison_to_primary": "$11,375 cheaper if found, $7,050 more expensive if escalate",
                    "distance_comparison_to_primary": "Much closer - within facility vs 1,150 km",
                    "time_comparison_to_primary": "Faster if found (1-2 hours), slower if escalate (5-7 hours)",
                    "comparison_to_primary": "Lower cost if found, but risky - may miss SLA if not found",
                    "pros": [
                        "Lowest cost if part is found ($1,000)",
                        "Fastest if found (1-2 hours)",
                        "No logistics complexity",
                        "Based on ownership mismatch variance - good chance of finding"
                    ],
                    "cons": [
                        "Risky - may not find the part",
                        "If not found, will miss SLA (only 2h 45m remaining)",
                        "Escalation to borrowing will take 5-7 hours total",
                        "Higher total cost if escalation needed ($29,425 vs $22,375)"
                    ],
                    "when_to_use": "If confidence in finding part is very high (>80%) and warehouse team can search immediately"
                }
            ],
            "physical_search_locations": [
                {
                    "location": "Quarantine Bin Q-05",
                    "likelihood": "High",
                    "estimated_search_time": "15 minutes",
                    "estimated_search_cost": "$40 labor",
                    "estimated_distance_within_facility": "500 meters from main warehouse",
                    "reason": "Ownership mismatch often occurs when parts are moved to quarantine for inspection and not updated in system",
                    "priority": 1
                },
                {
                    "location": "Main Warehouse Bin A-12",
                    "likelihood": "Medium",
                    "estimated_search_time": "10 minutes",
                    "estimated_search_cost": "$25 labor",
                    "estimated_distance_within_facility": "200 meters from receiving",
                    "reason": "Expected location - may be miscategorized or mislabeled",
                    "priority": 2
                },
                {
                    "location": "Inspection Area",
                    "likelihood": "Medium",
                    "estimated_search_time": "20 minutes",
                    "estimated_search_cost": "$50 labor",
                    "estimated_distance_within_facility": "600 meters from main warehouse",
                    "reason": "Parts undergoing inspection may not be updated in real-time inventory",
                    "priority": 3
                }
            ],
            "feasibility_analysis": {
                "sla_compliance_assessment": "Primary recommendation (borrow from Atlanta) will meet SLA with 1 hour buffer. Physical search is risky - only 2h 45m remaining means if search fails, escalation will miss SLA. OEM purchase will miss SLA by 21+ hours.",
                "cost_benefit_analysis": "Primary option ($22,375 total impact) provides best balance of speed and cost. Physical search has lowest cost if successful ($11,000) but highest risk. OEM purchase is prohibitively expensive ($287,625) and too slow.",
                "break_even_analysis": "Physical search is only worth the risk if probability of finding part is >80%. At <80% probability, the expected value of primary option is better when factoring in SLA penalties and downtime costs.",
                "distance_comparison": "Atlanta (1,150 km) is nearest source of confirmed available parts. Physical search is within facility. OEM shipping distance varies but irrelevant given timeline.",
                "time_comparison": "Physical search: 1-2 hours (if found). Primary option: 4-6 hours. OEM: 48-72 hours. Only physical search and primary option can meet SLA.",
                "distance_time_cost_relationship": "The 1,150 km distance to Atlanta enables 4-6 hour emergency air freight, which is acceptable for SLA. Closer locations would be better but none have confirmed inventory.",
                "roi_analysis": "Primary option provides best ROI: $4,375 cost to avoid $240,000+ in extended downtime. Physical search has better ROI if successful but carries execution risk.",
                "criticality_factors": [
                    "AOG situation - aircraft grounded",
                    "Only 2h 45m until SLA breach",
                    "Ownership mismatch suggests system error, not physical absence",
                    "Critical safety component (Radar Altimeter)",
                    "Partner airline relationship at stake"
                ],
                "risk_comparison": {
                    "primary_option_risk": "Low",
                    "alternative_risks": "Physical search: Medium-High (time risk). OEM purchase: Low execution risk but guaranteed SLA miss.",
                    "financial_risk_factors": [
                        "Air freight cost could increase if weather delays occur",
                        "Borrowing terms may include fees not yet negotiated",
                        "Extended AOG could cost $10,000-$24,000 per additional hour"
                    ],
                    "time_risk_factors": [
                        "Weather could delay air freight by 1-2 hours",
                        "Atlanta MRO may need time to locate and prepare part (30-60 min)",
                        "Customs or documentation could add 30-60 minutes",
                        "Installation could take longer if complications arise"
                    ],
                    "distance_risk_factors": [
                        "1,150 km distance means weather along route could cause delays",
                        "Single point of failure - if Atlanta shipment fails, no time for backup",
                        "Long distance increases logistics coordination complexity"
                    ]
                }
            },
            "network_insights": {
                "inventory_imbalance_detected": "Critical imbalance: Atlanta MRO has 12 units of PN-88231 sitting idle for 187 days while Dallas (major hub) has zero inventory and is experiencing AOG. This suggests poor demand forecasting and inventory distribution.",
                "carrying_cost_analysis": "12 units idle for 187 days at estimated $45,250/unit = $543,000 in tied-up capital. At 10% annual carrying cost, this is ~$27,800 in carrying costs over 187 days.",
                "opportunity_cost": "AOG situation could have been avoided with 1-2 units pre-positioned at Dallas. Opportunity cost of poor distribution: $240,000+ in potential downtime costs.",
                "recommended_rebalancing": "Transfer 2-3 units of PN-88231 from Atlanta to Dallas permanently. Atlanta retains 9-10 units (still well above their needs). This costs ~$1,500 in ground transport but prevents future AOG situations.",
                "estimated_rebalancing_cost": "$1,500 (ground transport for 2-3 units, non-urgent)",
                "estimated_annual_savings": "$50,000-$100,000 (avoiding 1-2 AOG situations per year + reduced carrying costs at Atlanta)",
                "preventive_measures": [
                    "Implement demand-based inventory distribution model",
                    "Set minimum stock levels for critical parts at major hubs",
                    "Regular inventory rebalancing (quarterly)",
                    "Improve real-time inventory tracking to prevent ownership mismatches",
                    "Implement automated alerts for parts with >90 days no movement"
                ],
                "root_cause_hypothesis": "Ownership mismatch likely caused by: (1) Part moved to quarantine for inspection without system update, (2) Data entry error during receiving, or (3) System synchronization issue between warehouse and inventory management system.",
                "long_term_time_savings": "Pre-positioning inventory at Dallas would reduce resolution time from 4-6 hours to 1-2 hours for future incidents.",
                "long_term_distance_optimization": "Distribute inventory based on hub importance and historical demand. Dallas (major hub) should have 2-3 units, Atlanta 8-9 units, with remaining distributed to other strategic locations.",
                "long_term_financial_impact": "Proper inventory distribution could save $75,000-$150,000 annually through: (1) Reduced emergency logistics costs, (2) Lower carrying costs, (3) Avoided AOG situations, (4) Better capital utilization."
            },
            "risk_mitigation": {
                "primary_risks": [
                    "Air freight delayed by weather",
                    "Atlanta MRO cannot locate part quickly",
                    "Part damaged in transit",
                    "Installation complications"
                ],
                "financial_risks": [
                    "Air freight cost overrun if special handling needed",
                    "Borrowing fees not yet negotiated with partner",
                    "Extended downtime if any delays occur",
                    "Potential SLA penalty fees"
                ],
                "potential_cost_overruns": [
                    "Air freight could increase to $3,500-$4,000 in bad weather",
                    "Expedited handling fees could add $200-$500",
                    "Each hour of delay adds $10,000-$24,000 in downtime costs"
                ],
                "potential_time_delays": [
                    "Weather delay: +1-2 hours ($10,000-$48,000 cost impact)",
                    "Part location delay at Atlanta: +30-60 min ($5,000-$24,000 cost impact)",
                    "Documentation/customs: +30-60 min ($5,000-$24,000 cost impact)",
                    "Installation complications: +1-2 hours ($10,000-$48,000 cost impact)"
                ],
                "distance_related_risks": [
                    "Weather systems along 1,150 km route could cause delays",
                    "Longer distance means more coordination points and potential failures",
                    "If shipment fails, distance makes recovery difficult within SLA"
                ],
                "backup_plan": "If Atlanta borrowing fails or is delayed beyond SLA: (1) Immediately escalate to OEM emergency order with premium expedited shipping, (2) Negotiate aircraft swap or passenger rebooking to minimize revenue loss, (3) Consider chartering dedicated freight if part becomes available elsewhere.",
                "backup_estimated_time": "8-12 hours (OEM emergency order with premium expedite)",
                "backup_estimated_cost": "$65,000 (part + premium expedite logistics)",
                "backup_estimated_distance": "Varies by OEM facility location",
                "backup_total_financial_impact": "$145,000 (cost + extended downtime)",
                "escalation_triggers": [
                    "If Atlanta cannot confirm part availability within 30 minutes - escalate to backup",
                    "If air freight cannot depart within 2 hours - escalate to backup",
                    "If any delay pushes ETA beyond SLA deadline - escalate to management and activate backup",
                    "If cost exceeds $7,000 - requires management approval",
                    "If total financial impact exceeds $35,000 - activate crisis management protocol"
                ],
                "critical_considerations": [
                    "AOG situation requires constant monitoring and communication",
                    "Partner relationship important - handle borrowing professionally",
                    "Document all actions for post-incident analysis",
                    "Consider passenger impact and rebooking options",
                    "Root cause analysis needed to prevent recurrence"
                ]
            }
        }
