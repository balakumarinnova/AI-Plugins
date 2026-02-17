"""
Cost Estimator Utility

Estimates various costs for recommendations
"""

from typing import Optional
from ..config import CostEstimationConfig


class CostEstimator:
    """
    Estimate costs for various operations
    """
    
    def __init__(self, config: CostEstimationConfig):
        """
        Initialize cost estimator
        
        Args:
            config: Cost estimation configuration
        """
        self.config = config
    
    def estimate_logistics_cost(self, distance_km: float, urgency: str = "normal") -> float:
        """
        Estimate logistics cost based on distance and urgency
        
        Args:
            distance_km: Distance in kilometers
            urgency: "emergency", "urgent", or "normal"
            
        Returns:
            Estimated logistics cost in USD
        """
        if urgency == "emergency":
            # Emergency air freight
            base_cost = distance_km * self.config.air_freight_per_km
            # Add premium for emergency
            return base_cost * 1.5
        elif urgency == "urgent":
            # Urgent air freight
            return distance_km * self.config.air_freight_per_km
        else:
            # Normal ground transport
            return distance_km * self.config.ground_transport_per_km
    
    def estimate_handling_fees(self, is_emergency: bool = False) -> float:
        """
        Estimate handling and processing fees
        
        Args:
            is_emergency: Whether this is an emergency situation
            
        Returns:
            Estimated handling fees in USD
        """
        base_fee = self.config.handling_fee_base
        if is_emergency:
            return base_fee * 1.5
        return base_fee
    
    def estimate_insurance(self, part_value: float) -> float:
        """
        Estimate insurance cost for transit
        
        Args:
            part_value: Value of the part in USD
            
        Returns:
            Estimated insurance cost in USD
        """
        return part_value * self.config.insurance_rate
    
    def estimate_downtime_cost(self, hours: float, is_aog: bool = True) -> float:
        """
        Estimate downtime cost
        
        Args:
            hours: Number of hours of downtime
            is_aog: Whether this is an AOG (Aircraft on Ground) situation
            
        Returns:
            Estimated downtime cost in USD
        """
        if is_aog:
            # AOG situations are very expensive
            return hours * self.config.aog_downtime_cost_per_hour
        else:
            # Non-AOG delays are less costly
            return hours * (self.config.aog_downtime_cost_per_hour * 0.3)
    
    def estimate_labor_cost(self, hours: float) -> float:
        """
        Estimate labor cost
        
        Args:
            hours: Number of labor hours
            
        Returns:
            Estimated labor cost in USD
        """
        return hours * self.config.labor_cost_per_hour
    
    def estimate_total_cost(
        self,
        part_cost: float,
        distance_km: float,
        urgency: str = "normal",
        is_emergency: bool = False,
        installation_hours: float = 1.0,
        other_costs: float = 0.0
    ) -> dict:
        """
        Estimate total cost breakdown
        
        Args:
            part_cost: Cost of the part (0 if borrowing)
            distance_km: Distance for logistics
            urgency: Urgency level
            is_emergency: Emergency situation flag
            installation_hours: Hours for installation
            other_costs: Any other miscellaneous costs
            
        Returns:
            Dictionary with cost breakdown
        """
        logistics = self.estimate_logistics_cost(distance_km, urgency)
        handling = self.estimate_handling_fees(is_emergency)
        insurance = self.estimate_insurance(part_cost) if part_cost > 0 else 0
        installation = self.estimate_labor_cost(installation_hours)
        
        total = part_cost + logistics + handling + insurance + installation + other_costs
        
        return {
            'part_cost': part_cost,
            'logistics_cost': logistics,
            'handling_fees': handling,
            'insurance': insurance,
            'installation_labor': installation,
            'other_costs': other_costs,
            'total_cost': total
        }
    
    def format_cost(self, cost: float) -> str:
        """
        Format cost for display
        
        Args:
            cost: Cost in USD
            
        Returns:
            Formatted string (e.g., "$1,234.56")
        """
        return f"${cost:,.2f}"
    
    def estimate_carrying_cost(self, part_value: float, days_idle: int, annual_rate: float = 0.10) -> float:
        """
        Estimate carrying cost for idle inventory
        
        Args:
            part_value: Value of the part
            days_idle: Number of days the part has been idle
            annual_rate: Annual carrying cost rate (default 10%)
            
        Returns:
            Estimated carrying cost in USD
        """
        daily_rate = annual_rate / 365
        return part_value * daily_rate * days_idle
