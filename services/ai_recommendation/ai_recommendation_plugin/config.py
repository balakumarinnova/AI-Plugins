"""
Configuration management for AI Recommendation Plugin
"""

import os
import json
from typing import Dict, Any, Optional
from dataclasses import dataclass, field


@dataclass
class LLMConfig:
    """LLM provider configuration"""
    provider: str = "azure_openai"  # or "gemini"
    api_key: str = ""
    endpoint: str = ""
    model: str = "gpt-4"
    temperature: float = 0.3
    max_tokens: int = 4000
    timeout: int = 60
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'LLMConfig':
        return cls(**{k: v for k, v in data.items() if k in cls.__annotations__})


@dataclass
class DatabaseConfig:
    """Database configuration"""
    connection_string: str = ""
    pool_size: int = 5
    max_overflow: int = 10
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'DatabaseConfig':
        return cls(**{k: v for k, v in data.items() if k in cls.__annotations__})


@dataclass
class CostEstimationConfig:
    """Cost estimation parameters"""
    air_freight_per_km: float = 2.5
    ground_transport_per_km: float = 0.5
    handling_fee_base: float = 350.0
    insurance_rate: float = 0.005
    aog_downtime_cost_per_hour: float = 10000.0
    labor_cost_per_hour: float = 150.0
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'CostEstimationConfig':
        return cls(**{k: v for k, v in data.items() if k in cls.__annotations__})


@dataclass
class DistanceConfig:
    """Distance calculation configuration"""
    # Airport coordinates mapping (IATA code -> (lat, lon))
    airport_coordinates: Dict[str, tuple] = field(default_factory=lambda: {
        "DFW": (32.8998, -97.0403),  # Dallas Fort Worth
        "ATL": (33.6407, -84.4277),  # Atlanta
        "ORD": (41.9742, -87.9073),  # Chicago O'Hare
        "LAX": (33.9416, -118.4085), # Los Angeles
        "JFK": (40.6413, -73.7781),  # New York JFK
        "MIA": (25.7959, -80.2870),  # Miami
        "SEA": (47.4502, -122.3088), # Seattle
        "DEN": (39.8561, -104.6737), # Denver
        "SFO": (37.6213, -122.3790), # San Francisco
        "LAS": (36.0840, -115.1537), # Las Vegas
    })
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'DistanceConfig':
        return cls(**{k: v for k, v in data.items() if k in cls.__annotations__})


@dataclass
class Config:
    """Main configuration class"""
    llm: LLMConfig = field(default_factory=LLMConfig)
    database: DatabaseConfig = field(default_factory=DatabaseConfig)
    cost_estimation: CostEstimationConfig = field(default_factory=CostEstimationConfig)
    distance: DistanceConfig = field(default_factory=DistanceConfig)
    cache_ttl: int = 86400  # 24 hours in seconds
    enable_caching: bool = True
    debug: bool = False
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'Config':
        """Create config from dictionary"""
        return cls(
            llm=LLMConfig.from_dict(data.get('llm', {})),
            database=DatabaseConfig.from_dict(data.get('database', {})),
            cost_estimation=CostEstimationConfig.from_dict(data.get('cost_estimation', {})),
            distance=DistanceConfig.from_dict(data.get('distance', {})),
            cache_ttl=data.get('cache_ttl', 86400),
            enable_caching=data.get('enable_caching', True),
            debug=data.get('debug', False)
        )
    
    @classmethod
    def from_json_file(cls, filepath: str) -> 'Config':
        """Load config from JSON file"""
        with open(filepath, 'r') as f:
            data = json.load(f)
        return cls.from_dict(data)
    
    @classmethod
    def from_env(cls) -> 'Config':
        """Load config from environment variables"""
        return cls(
            llm=LLMConfig(
                provider=os.getenv('LLM_PROVIDER', 'azure_openai'),
                api_key=os.getenv('LLM_API_KEY', ''),
                endpoint=os.getenv('LLM_ENDPOINT', ''),
                model=os.getenv('LLM_MODEL', 'gpt-4'),
                temperature=float(os.getenv('LLM_TEMPERATURE', '0.3')),
                max_tokens=int(os.getenv('LLM_MAX_TOKENS', '4000')),
                timeout=int(os.getenv('LLM_TIMEOUT', '60'))
            ),
            database=DatabaseConfig(
                connection_string=os.getenv('DATABASE_URL', ''),
                pool_size=int(os.getenv('DB_POOL_SIZE', '5')),
                max_overflow=int(os.getenv('DB_MAX_OVERFLOW', '10'))
            ),
            cost_estimation=CostEstimationConfig(
                air_freight_per_km=float(os.getenv('AIR_FREIGHT_PER_KM', '2.5')),
                ground_transport_per_km=float(os.getenv('GROUND_TRANSPORT_PER_KM', '0.5')),
                handling_fee_base=float(os.getenv('HANDLING_FEE_BASE', '350.0')),
                insurance_rate=float(os.getenv('INSURANCE_RATE', '0.005')),
                aog_downtime_cost_per_hour=float(os.getenv('AOG_DOWNTIME_COST_PER_HOUR', '10000.0')),
                labor_cost_per_hour=float(os.getenv('LABOR_COST_PER_HOUR', '150.0'))
            ),
            cache_ttl=int(os.getenv('CACHE_TTL', '86400')),
            enable_caching=os.getenv('ENABLE_CACHING', 'true').lower() == 'true',
            debug=os.getenv('DEBUG', 'false').lower() == 'true'
        )
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert config to dictionary"""
        return {
            'llm': self.llm.__dict__,
            'database': self.database.__dict__,
            'cost_estimation': self.cost_estimation.__dict__,
            'distance': self.distance.__dict__,
            'cache_ttl': self.cache_ttl,
            'enable_caching': self.enable_caching,
            'debug': self.debug
        }
