"""GMP limits for cannabis cultivation quality control."""

# Hardcoded GMP limits for indoor medical cannabis cultivation
# These values are based on industry best practices and regulatory requirements

GMP_LIMITS = {
    'temperature_min': 20.0,
    'temperature_max': 25.0,
    'humidity_min': 40,
    'humidity_max': 60,
    'ph_min': 5.5,
    'ph_max': 6.5,
    'light_intensity_min': 8000,
    'light_intensity_max': 10000,
}

# Parameter descriptions for display purposes
PARAMETER_DESCRIPTIONS = {
    'temperature': 'Temperature (°C)',
    'humidity': 'Relative Humidity (%)',
    'ph_value': 'pH Value',
    'light_intensity': 'Light Intensity (lux)',
}

# Color coding for compliance display
COMPLIANCE_COLORS = {
    'compliant': '#4CAF50',  # Green
    'non_compliant': '#F44336',  # Red
    'warning': '#FFC107',  # Yellow/Orange
}