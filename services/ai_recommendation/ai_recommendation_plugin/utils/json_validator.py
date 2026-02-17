"""
JSON Input Validator for AI Recommendation Plugin

Validates the input JSON format to ensure all required fields are present
"""

from typing import Dict, Any, List, Optional
import logging

logger = logging.getLogger(__name__)


class ValidationError(Exception):
    """Custom exception for validation errors"""
    pass


class JSONValidator:
    """Validator for input JSON format"""
    
    REQUIRED_FIELDS = [
        'anomaly_id',
        'part_no',
        'type',
        'severity',
        'description',
        'location',
        'sla_remaining',
        'forecast_7_day_qty',
        'forecast_30_day_qty',
        'current_stock_available',
        'alternative_parts',
        'alias_parts',
        'anomaly_details'
    ]
    
    VALID_TYPES = [
        'Missing At Airline',
        'Missing At Partner',
        'Misplaced',
        'Excess at OEM / Pool'
    ]
    
    VALID_SEVERITIES = ['Critical', 'High', 'Medium', 'Low']
    
    @staticmethod
    def validate(data: Dict[str, Any]) -> bool:
        """
        Validate input JSON format
        
        Args:
            data: Input JSON dictionary
            
        Returns:
            True if valid
            
        Raises:
            ValidationError: If validation fails
        """
        try:
            # Check required fields
            JSONValidator._validate_required_fields(data)
            
            # Validate field types
            JSONValidator._validate_field_types(data)
            
            # Validate anomaly details based on type
            JSONValidator._validate_anomaly_details(data)
            
            # Validate alternative and alias parts data
            JSONValidator._validate_parts_data(data)
            
            logger.info(f"Validation successful for anomaly {data.get('anomaly_id')}")
            return True
            
        except ValidationError as e:
            logger.error(f"Validation failed: {str(e)}")
            raise
    
    @staticmethod
    def _validate_required_fields(data: Dict[str, Any]):
        """Check all required fields are present"""
        missing_fields = [field for field in JSONValidator.REQUIRED_FIELDS if field not in data]
        
        if missing_fields:
            raise ValidationError(f"Missing required fields: {', '.join(missing_fields)}")
    
    @staticmethod
    def _validate_field_types(data: Dict[str, Any]):
        """Validate field types and values"""
        # Validate type
        if data['type'] not in JSONValidator.VALID_TYPES:
            raise ValidationError(
                f"Invalid type '{data['type']}'. Must be one of: {', '.join(JSONValidator.VALID_TYPES)}"
            )
        
        # Validate severity
        if data['severity'] not in JSONValidator.VALID_SEVERITIES:
            raise ValidationError(
                f"Invalid severity '{data['severity']}'. Must be one of: {', '.join(JSONValidator.VALID_SEVERITIES)}"
            )
        
        # Validate forecast quantities are integers
        for field in ['forecast_7_day_qty', 'forecast_30_day_qty', 'current_stock_available']:
            if not isinstance(data[field], int):
                raise ValidationError(f"Field '{field}' must be an integer")
        
        # Validate arrays
        if not isinstance(data['alternative_parts'], list):
            raise ValidationError("Field 'alternative_parts' must be an array")
        
        if not isinstance(data['alias_parts'], list):
            raise ValidationError("Field 'alias_parts' must be an array")
    
    @staticmethod
    def _validate_anomaly_details(data: Dict[str, Any]):
        """Validate anomaly_details structure based on type"""
        details = data.get('anomaly_details', {})
        anomaly_type = data['type']
        
        if anomaly_type == 'Missing At Airline':
            required = ['part_no', 'description', 'owner', 'expected_location', 'current_location', 'network_impact']
        elif anomaly_type == 'Missing At Partner':
            required = ['part_no', 'description', 'owner', 'expected_location', 'current_location', 'network_impact']
        elif anomaly_type == 'Misplaced':
            required = ['part_no', 'description', 'owner', 'expected_location', 'actual_location', 'qty', 'impact', 'last_movement']
        elif anomaly_type == 'Excess at OEM / Pool':
            required = ['part_no', 'description', 'owner', 'location', 'qty', 'days_no_movement']
        else:
            raise ValidationError(f"Unknown anomaly type: {anomaly_type}")
        
        missing = [field for field in required if field not in details]
        if missing:
            raise ValidationError(
                f"Missing fields in anomaly_details for type '{anomaly_type}': {', '.join(missing)}"
            )
    
    @staticmethod
    def _validate_parts_data(data: Dict[str, Any]):
        """Validate alternative_parts_data and alias_parts_data"""
        # Validate alternative parts data
        if 'alternative_parts_data' in data:
            alt_parts = data['alternative_parts']
            alt_data = data['alternative_parts_data']
            
            if not isinstance(alt_data, list):
                raise ValidationError("Field 'alternative_parts_data' must be an array")
            
            # Check that all parts in alternative_parts have corresponding data
            data_part_nos = {part['part_no'] for part in alt_data if 'part_no' in part}
            for part_no in alt_parts:
                if part_no not in data_part_nos:
                    logger.warning(f"Alternative part '{part_no}' listed but no data provided")
        
        # Validate alias parts data
        if 'alias_parts_data' in data:
            alias_parts = data['alias_parts']
            alias_data = data['alias_parts_data']
            
            if not isinstance(alias_data, list):
                raise ValidationError("Field 'alias_parts_data' must be an array")
            
            # Check that all parts in alias_parts have corresponding data
            data_part_nos = {part['part_no'] for part in alias_data if 'part_no' in part}
            for part_no in alias_parts:
                if part_no not in data_part_nos:
                    logger.warning(f"Alias part '{part_no}' listed but no data provided")
    
    @staticmethod
    def get_schema_info() -> Dict[str, Any]:
        """
        Get schema information for documentation
        
        Returns:
            Dictionary with schema details
        """
        return {
            'required_fields': JSONValidator.REQUIRED_FIELDS,
            'valid_types': JSONValidator.VALID_TYPES,
            'valid_severities': JSONValidator.VALID_SEVERITIES,
            'anomaly_details_structure': {
                'Missing At Airline': ['part_no', 'description', 'owner', 'expected_location', 'current_location', 'network_impact'],
                'Missing At Partner': ['part_no', 'description', 'owner', 'expected_location', 'current_location', 'network_impact'],
                'Misplaced': ['part_no', 'description', 'owner', 'expected_location', 'actual_location', 'qty', 'impact', 'last_movement'],
                'Excess at OEM / Pool': ['part_no', 'description', 'owner', 'location', 'qty', 'days_no_movement']
            }
        }
