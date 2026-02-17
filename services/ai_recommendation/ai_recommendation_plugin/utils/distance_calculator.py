"""
Distance Calculator Utility

Calculates distances between locations using coordinates
"""

import math
from typing import Tuple, Optional, Dict
from ..config import DistanceConfig


class DistanceCalculator:
    """
    Calculate distances between locations
    """
    
    def __init__(self, config: DistanceConfig):
        """
        Initialize distance calculator
        
        Args:
            config: Distance configuration with airport coordinates
        """
        self.config = config
        self.airport_coords = config.airport_coordinates
    
    def calculate_distance(self, location1: str, location2: str) -> Optional[float]:
        """
        Calculate distance between two locations in kilometers
        
        Args:
            location1: First location (e.g., "Dallas DFW" or "DFW")
            location2: Second location (e.g., "Atlanta MRO" or "ATL")
            
        Returns:
            Distance in kilometers or None if coordinates not found
        """
        coords1 = self._get_coordinates(location1)
        coords2 = self._get_coordinates(location2)
        
        if coords1 is None or coords2 is None:
            return None
        
        return self._haversine_distance(coords1, coords2)
    
    def _get_coordinates(self, location: str) -> Optional[Tuple[float, float]]:
        """
        Extract coordinates from location string
        
        Args:
            location: Location string (e.g., "Dallas DFW", "DFW", "Atlanta MRO")
            
        Returns:
            (latitude, longitude) tuple or None if not found
        """
        # Extract airport code from location string
        location_upper = location.upper()
        
        # Check each known airport code
        for code, coords in self.airport_coords.items():
            if code in location_upper:
                return coords
        
        return None
    
    def _haversine_distance(self, coords1: Tuple[float, float], coords2: Tuple[float, float]) -> float:
        """
        Calculate distance between two coordinates using Haversine formula
        
        Args:
            coords1: (latitude, longitude) of first point
            coords2: (latitude, longitude) of second point
            
        Returns:
            Distance in kilometers
        """
        lat1, lon1 = coords1
        lat2, lon2 = coords2
        
        # Earth's radius in kilometers
        R = 6371.0
        
        # Convert to radians
        lat1_rad = math.radians(lat1)
        lon1_rad = math.radians(lon1)
        lat2_rad = math.radians(lat2)
        lon2_rad = math.radians(lon2)
        
        # Haversine formula
        dlat = lat2_rad - lat1_rad
        dlon = lon2_rad - lon1_rad
        
        a = math.sin(dlat / 2)**2 + math.cos(lat1_rad) * math.cos(lat2_rad) * math.sin(dlon / 2)**2
        c = 2 * math.asin(math.sqrt(a))
        
        distance = R * c
        return distance
    
    def format_distance(self, distance_km: float) -> str:
        """
        Format distance for display
        
        Args:
            distance_km: Distance in kilometers
            
        Returns:
            Formatted string (e.g., "1,150 km" or "715 miles")
        """
        # Format in kilometers
        km_str = f"{distance_km:,.0f} km"
        
        # Also provide miles
        distance_miles = distance_km * 0.621371
        miles_str = f"{distance_miles:,.0f} miles"
        
        return f"{km_str} ({miles_str})"
    
    def get_nearest_location(self, target: str, candidates: list) -> Optional[Tuple[str, float]]:
        """
        Find nearest location from a list of candidates
        
        Args:
            target: Target location
            candidates: List of candidate locations
            
        Returns:
            (nearest_location, distance) tuple or None
        """
        nearest = None
        min_distance = float('inf')
        
        for candidate in candidates:
            distance = self.calculate_distance(target, candidate)
            if distance is not None and distance < min_distance:
                min_distance = distance
                nearest = candidate
        
        if nearest is not None:
            return (nearest, min_distance)
        
        return None
