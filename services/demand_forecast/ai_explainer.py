"""
AI Explainer - Azure OpenAI Integration
Generates natural language explanations for demand forecasts
"""

import os
from openai import AzureOpenAI
from dotenv import load_dotenv

# Load environment variables
load_dotenv()


class AIExplainer:
    """Generate AI-powered explanations using Azure OpenAI"""
    
    def __init__(self):
        self.endpoint = os.getenv('AZURE_OPENAI_ENDPOINT')
        self.api_key = os.getenv('AZURE_OPENAI_API_KEY')
        self.deployment = os.getenv('AZURE_OPENAI_DEPLOYMENT', 'gpt-4o')
        
        if self.endpoint and self.api_key:
            self.client = AzureOpenAI(
                azure_endpoint=self.endpoint,
                api_key=self.api_key,
                api_version="2024-02-15-preview"
            )
            print(f"✓ Azure OpenAI initialized (Deployment: {self.deployment})")
        else:
            self.client = None
            print("⚠ Azure OpenAI not configured")
    
    def create_prompt(self, forecast_result):
        """Create detailed prompt for Azure OpenAI"""
        
        from datetime import datetime
        
        part_info = forecast_result['part_information']
        prediction = forecast_result['forecast_prediction']
        status = forecast_result['current_status']
        metadata = forecast_result['metadata']
        
        # Get current date for context
        current_date = datetime.now().strftime('%Y-%m-%d')
        
        prompt = f"""You are an expert aviation maintenance and supply chain analyst. Analyze this demand forecast for an airline part and provide a clear, actionable explanation.

IMPORTANT CONTEXT:
- Today's Date: {current_date}
- Forecast Generated: {metadata['forecast_date']}

PART INFORMATION:
- Part Number: {part_info['part_number']}
- Description: {part_info['description']}
- ATA Chapter: {part_info['ata_chapter']}
- Criticality: {part_info['criticality']}

FORECAST PREDICTION:
- Predicted Date: {prediction['predicted_date']}
- Days Until Demand: {prediction['days_until_demand']} days
- Date Range: {prediction['date_range']['start']} to {prediction['date_range']['end']}
- Quantity Needed: {prediction['demand_quantity']} unit(s)
- Confidence Score: {prediction['confidence_score']}% ({prediction['confidence_level']})

CURRENT STATUS:
- Remaining Useful Life: {status['rul_hours']} hours ({status['rul_percentage']:.0f}%)
- Health Index: {status['health_index']}/100
- Failure Probability: {status['failure_probability']}%
- Current Stock: {status['stock_available']} units
- Stock Status: {status['stock_status']}

Please provide a comprehensive analysis with the following sections:

1. EXECUTIVE SUMMARY (2-3 sentences):
   - What does this forecast mean in simple terms?
   - Key takeaway for decision makers

2. DETAILED ANALYSIS (1 paragraph):
   - Why is this part needed at this time?
   - What factors led to this prediction?
   - How do RUL, health metrics, and consumption patterns support this forecast?

3. ACTION PLAN (bullet points with specific timelines):
   - What specific actions should be taken and when?
   - Use RELATIVE timelines from today's date ({current_date})
   - Example: "Within 30 days", "By Q2 2026", "In 6 months"
   - Include procurement recommendations
   - Consider lead times and buffer stock
   - Mention monitoring requirements

4. RISK ASSESSMENT (2-3 sentences):
   - What are the risks if this forecast is ignored?
   - What could go wrong?
   - Impact on operations

Format your response with clear section headers."""

        return prompt
    
    def parse_response(self, ai_response):
        """Parse AI response into structured format"""
        
        sections = {
            'executive_summary': '',
            'detailed_analysis': '',
            'action_plan': '',
            'risk_assessment': ''
        }
        
        # Simple parsing - look for section headers
        lines = ai_response.split('\n')
        current_section = None
        
        for line in lines:
            line_lower = line.lower().strip()
            
            if 'executive summary' in line_lower or line_lower.startswith('1.'):
                current_section = 'executive_summary'
                continue
            elif 'detailed analysis' in line_lower or line_lower.startswith('2.'):
                current_section = 'detailed_analysis'
                continue
            elif 'action plan' in line_lower or line_lower.startswith('3.'):
                current_section = 'action_plan'
                continue
            elif 'risk assessment' in line_lower or line_lower.startswith('4.'):
                current_section = 'risk_assessment'
                continue
            elif current_section and line.strip():
                sections[current_section] += line + '\n'
        
        # Clean up sections
        for key in sections:
            sections[key] = sections[key].strip()
        
        return sections
    
    def generate_explanation(self, forecast_result):
        """Generate natural language explanation of the forecast"""
        
        if not self.client:
            return {
                'executive_summary': 'AI explanation not available - Azure OpenAI not configured',
                'detailed_analysis': 'Please configure Azure OpenAI credentials in .env file',
                'action_plan': 'Review forecast data manually',
                'risk_assessment': 'Unable to assess risks without AI analysis'
            }
        
        # Create prompt
        prompt = self.create_prompt(forecast_result)
        
        try:
            # Call Azure OpenAI
            response = self.client.chat.completions.create(
                model=self.deployment,
                messages=[
                    {
                        "role": "system",
                        "content": """You are an expert aviation maintenance and supply chain analyst. 
                        Your role is to explain demand forecasts for airline parts in clear, actionable language 
                        that maintenance managers and procurement teams can understand. Focus on:
                        1. What the forecast means in practical terms
                        2. Why this prediction was made
                        3. What actions should be taken
                        4. Any risks or concerns
                        Be concise, professional, and action-oriented."""
                    },
                    {
                        "role": "user",
                        "content": prompt
                    }
                ],
                temperature=0.7,
                max_tokens=800
            )
            
            # Parse response
            ai_response = response.choices[0].message.content
            explanation = self.parse_response(ai_response)
            
            return explanation
            
        except Exception as e:
            print(f"⚠ AI explanation generation failed: {e}")
            return {
                'executive_summary': f'AI explanation generation failed: {str(e)}',
                'detailed_analysis': 'Please review forecast data manually',
                'action_plan': 'Contact support if this error persists',
                'risk_assessment': 'Unable to assess risks due to AI error'
            }
