# AI Recommendation Plugin - Final Input JSON Format

## Mandatory Fields (Always Present)

### Primary Anomaly Fields
| Field | Type | Description | Example |
|-------|------|-------------|---------|
| `anomaly_id` | string | Unique anomaly identifier | "ANO-2401" |
| `part_no` | string | Primary part number | "PN-88231" |
| `type` | string | Anomaly type | "Missing At Airline", "Missing At Partner", "Misplaced", "Excess at OEM / Pool" |
| `severity` | string | Severity level | "Critical", "High", "Medium", "Low" |
| `description` | string | Anomaly description | "Radar Altimeter expected at Dallas..." |
| `location` | string | Location where anomaly detected | "Dallas DFW" |
| `sla_remaining` | string | Time remaining to resolve | "2h 45m" |
| `forecast_7_day_qty` | integer | Forecasted quantity for next 7 days | 2 |
| `forecast_30_day_qty` | integer | Forecasted quantity for next 30 days | 8 |
| `current_stock_available` | integer | Current stock available | 0 |
| `alternative_parts` | array | List of alternative part numbers | ["PN-88232", "PN-77845"] |
| `alias_parts` | array | List of alias part numbers | ["PN-88231-A", "PN-88231-B"] |

### Anomaly Details (Based on Type)

#### 1. Missing At Airline
- `part_no`
- `description`
- `owner`
- `expected_location`
- `current_location`
- `network_impact`

#### 2. Missing At Partner
- `part_no`
- `description`
- `owner`
- `expected_location`
- `current_location`
- `network_impact`

#### 3. Misplaced
- `part_no`
- `description`
- `owner`
- `expected_location`
- `actual_location`
- `qty`
- `impact`
- `last_movement`

#### 4. Excess at OEM / Pool
- `part_no`
- `description`
- `owner`
- `location`
- `qty`
- `days_no_movement`

---

## Complete JSON Structure

```json
{
  // === MANDATORY PRIMARY FIELDS ===
  "anomaly_id": "string",
  "part_no": "string",
  "type": "Missing At Airline | Missing At Partner | Misplaced | Excess at OEM / Pool",
  "severity": "Critical | High | Medium | Low",
  "description": "string",
  "location": "string",
  "sla_remaining": "string",
  "forecast_7_day_qty": integer,
  "forecast_30_day_qty": integer,
  "current_stock_available": integer,
  "alternative_parts": ["part_no1", "part_no2"],
  "alias_parts": ["part_no1", "part_no2"],
  
  // === ANOMALY DETAILS (structure depends on type) ===
  "anomaly_details": {
    // Fields based on anomaly type
  },
  
  // === ALTERNATIVE PARTS DATA (if any) ===
  "alternative_parts_data": [
    {
      // Same structure as primary anomaly
      "part_no": "string",
      "type": "string",
      "severity": "string",
      "description": "string",
      "location": "string",
      "sla_remaining": "string",
      "forecast_7_day_qty": integer,
      "forecast_30_day_qty": integer,
      "current_stock_available": integer,
      "alternative_parts": [],
      "alias_parts": [],
      "details": {
        // Fields based on this part's type
      }
    }
  ],
  
  // === ALIAS PARTS DATA (if any) ===
  "alias_parts_data": [
    {
      // Same structure as primary anomaly
      "part_no": "string",
      "type": "string",
      "severity": "string",
      "description": "string",
      "location": "string",
      "sla_remaining": "string",
      "forecast_7_day_qty": integer,
      "forecast_30_day_qty": integer,
      "current_stock_available": integer,
      "alternative_parts": [],
      "alias_parts": [],
      "details": {
        // Fields based on this part's type
      }
    }
  ]
}
```

---

## Example 1: Missing At Airline (with Alias and Alternative Parts)

```json
{
  "anomaly_id": "ANO-2401",
  "part_no": "PN-88231",
  "type": "Missing At Airline",
  "severity": "Critical",
  "description": "Radar Altimeter expected at Dallas DFW, not found in physical inventory",
  "location": "Dallas DFW",
  "sla_remaining": "2h 45m",
  "forecast_7_day_qty": 2,
  "forecast_30_day_qty": 8,
  "current_stock_available": 0,
  "alternative_parts": ["PN-88232", "PN-77845"],
  "alias_parts": ["PN-88231-A", "PN-88231-B"],
  
  "anomaly_details": {
    "part_no": "PN-88231",
    "description": "Radar Altimeter",
    "owner": "Partner Airline",
    "expected_location": "Dallas DFW",
    "current_location": "Unknown",
    "network_impact": "AOG - Aircraft on Ground"
  },
  
  "alternative_parts_data": [
    {
      "part_no": "PN-88232",
      "type": "Excess at OEM / Pool",
      "severity": "Low",
      "description": "Radar Altimeter (Next Generation Model)",
      "location": "Chicago ORD",
      "sla_remaining": "N/A",
      "forecast_7_day_qty": 0,
      "forecast_30_day_qty": 1,
      "current_stock_available": 8,
      "alternative_parts": [],
      "alias_parts": [],
      "details": {
        "part_no": "PN-88232",
        "description": "Radar Altimeter (Next Gen)",
        "owner": "OEM Pool",
        "location": "Chicago ORD",
        "qty": 8,
        "days_no_movement": 120
      }
    }
  ],
  
  "alias_parts_data": [
    {
      "part_no": "PN-88231-B",
      "type": "Misplaced",
      "severity": "Medium",
      "description": "Radar Altimeter (Legacy Part Number)",
      "location": "Houston IAH",
      "sla_remaining": "N/A",
      "forecast_7_day_qty": 0,
      "forecast_30_day_qty": 0,
      "current_stock_available": 1,
      "alternative_parts": [],
      "alias_parts": [],
      "details": {
        "part_no": "PN-88231-B",
        "description": "Radar Altimeter",
        "owner": "Partner Airline",
        "expected_location": "Dallas DFW",
        "actual_location": "Houston IAH",
        "qty": 1,
        "impact": "Medium",
        "last_movement": "2026-01-10"
      }
    }
  ]
}
```

---

## Example 2: Missing At Partner

```json
{
  "anomaly_id": "ANO-3502",
  "part_no": "PN-45678",
  "type": "Missing At Partner",
  "severity": "High",
  "description": "Hydraulic Pump missing at partner facility",
  "location": "London Heathrow",
  "sla_remaining": "6h 30m",
  "forecast_7_day_qty": 1,
  "forecast_30_day_qty": 3,
  "current_stock_available": 0,
  "alternative_parts": ["PN-45679"],
  "alias_parts": [],
  
  "anomaly_details": {
    "part_no": "PN-45678",
    "description": "Hydraulic Pump Assembly",
    "owner": "Partner MRO",
    "expected_location": "London Heathrow",
    "current_location": "Unknown",
    "network_impact": "High - Scheduled maintenance delayed"
  },
  
  "alternative_parts_data": [
    {
      "part_no": "PN-45679",
      "type": "Excess at OEM / Pool",
      "severity": "Low",
      "description": "Hydraulic Pump Assembly (Upgraded Model)",
      "location": "Frankfurt Main",
      "sla_remaining": "N/A",
      "forecast_7_day_qty": 0,
      "forecast_30_day_qty": 0,
      "current_stock_available": 4,
      "alternative_parts": [],
      "alias_parts": [],
      "details": {
        "part_no": "PN-45679",
        "description": "Hydraulic Pump Assembly (Upgraded)",
        "owner": "OEM Pool",
        "location": "Frankfurt Main",
        "qty": 4,
        "days_no_movement": 65
      }
    }
  ],
  
  "alias_parts_data": []
}
```

---

## Example 3: Misplaced

```json
{
  "anomaly_id": "ANO-7823",
  "part_no": "PN-99234",
  "type": "Misplaced",
  "severity": "Medium",
  "description": "Landing Gear Component found at wrong location",
  "location": "New York JFK",
  "sla_remaining": "12h 00m",
  "forecast_7_day_qty": 0,
  "forecast_30_day_qty": 2,
  "current_stock_available": 1,
  "alternative_parts": [],
  "alias_parts": ["PN-99234-OLD"],
  
  "anomaly_details": {
    "part_no": "PN-99234",
    "description": "Landing Gear Actuator",
    "owner": "Main Airline",
    "expected_location": "New York JFK - Hangar 5",
    "actual_location": "New York JFK - Warehouse B",
    "qty": 1,
    "impact": "Medium",
    "last_movement": "2026-01-15"
  },
  
  "alternative_parts_data": [],
  
  "alias_parts_data": [
    {
      "part_no": "PN-99234-OLD",
      "type": "Excess at OEM / Pool",
      "severity": "Low",
      "description": "Landing Gear Actuator (Old Part Number)",
      "location": "Boston Logan",
      "sla_remaining": "N/A",
      "forecast_7_day_qty": 0,
      "forecast_30_day_qty": 0,
      "current_stock_available": 2,
      "alternative_parts": [],
      "alias_parts": [],
      "details": {
        "part_no": "PN-99234-OLD",
        "description": "Landing Gear Actuator",
        "owner": "Main Airline",
        "location": "Boston Logan",
        "qty": 2,
        "days_no_movement": 210
      }
    }
  ]
}
```

---

## Example 4: Excess at OEM / Pool

```json
{
  "anomaly_id": "ANO-5501",
  "part_no": "PN-12345",
  "type": "Excess at OEM / Pool",
  "severity": "Low",
  "description": "Excess inventory of APU components at OEM facility",
  "location": "Phoenix Sky Harbor",
  "sla_remaining": "N/A",
  "forecast_7_day_qty": 0,
  "forecast_30_day_qty": 0,
  "current_stock_available": 25,
  "alternative_parts": [],
  "alias_parts": ["PN-12345-A", "PN-12345-B"],
  
  "anomaly_details": {
    "part_no": "PN-12345",
    "description": "APU Starter Motor",
    "owner": "OEM Pool",
    "location": "Phoenix Sky Harbor",
    "qty": 25,
    "days_no_movement": 345
  },
  
  "alternative_parts_data": [],
  
  "alias_parts_data": [
    {
      "part_no": "PN-12345-A",
      "type": "Missing At Airline",
      "severity": "High",
      "description": "APU Starter Motor (Manufacturer Variant)",
      "location": "Denver International",
      "sla_remaining": "8h 15m",
      "forecast_7_day_qty": 1,
      "forecast_30_day_qty": 3,
      "current_stock_available": 0,
      "alternative_parts": [],
      "alias_parts": [],
      "details": {
        "part_no": "PN-12345-A",
        "description": "APU Starter Motor",
        "owner": "Partner Airline",
        "expected_location": "Denver International",
        "current_location": "Unknown",
        "network_impact": "Medium - Backup aircraft available"
      }
    },
    {
      "part_no": "PN-12345-B",
      "type": "Excess at OEM / Pool",
      "severity": "Low",
      "description": "APU Starter Motor (Legacy Code)",
      "location": "Atlanta Hartsfield",
      "sla_remaining": "N/A",
      "forecast_7_day_qty": 0,
      "forecast_30_day_qty": 1,
      "current_stock_available": 8,
      "alternative_parts": [],
      "alias_parts": [],
      "details": {
        "part_no": "PN-12345-B",
        "description": "APU Starter Motor",
        "owner": "Main Airline",
        "location": "Atlanta Hartsfield",
        "qty": 8,
        "days_no_movement": 156
      }
    }
  ]
}
```

---

## Key Rules

### 1. **Mandatory Fields**
All primary fields must always be present, even if some values are `null`, `0`, or empty arrays.

### 2. **Anomaly Details Structure**
The `anomaly_details` object structure changes based on the `type` field:
- **Missing At Airline** → 6 fields (part_no, description, owner, expected_location, current_location, network_impact)
- **Missing At Partner** → 6 fields (same as Missing At Airline)
- **Misplaced** → 8 fields (includes qty, impact, last_movement, uses actual_location instead of current_location)
- **Excess at OEM / Pool** → 6 fields (part_no, description, owner, location, qty, days_no_movement)

### 3. **Alternative and Alias Parts**
- If `alternative_parts` array has values, `alternative_parts_data` must contain the full data for each part
- If `alias_parts` array has values, `alias_parts_data` must contain the full data for each part
- Each part in these arrays follows the **same structure** as the primary anomaly (all mandatory fields + details)

### 4. **Nested Parts**
Alternative and alias parts can themselves have `alternative_parts` and `alias_parts` arrays, but typically these will be empty `[]` to avoid deep nesting.

### 5. **Type-Specific Details**
Each part (primary, alternative, alias) has a `details` object that matches its `type` field.

---

## Summary

✅ **Primary anomaly** has all mandatory fields  
✅ **Anomaly details** structure depends on anomaly type  
✅ **Alternative parts** listed in array + full data in `alternative_parts_data`  
✅ **Alias parts** listed in array + full data in `alias_parts_data`  
✅ **Each part** (primary, alternative, alias) has the same structure  
✅ **Type determines** which fields are in the `details` object  

This format provides complete context for the LLM to analyze all available options and generate intelligent recommendations.
