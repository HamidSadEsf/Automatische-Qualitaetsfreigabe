"""OpenAI API configuration for vision-based PDF extraction."""

import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# OpenAI API configuration
OPENAI_CONFIG = {
    'api_key': os.getenv('OPENAI_API_KEY'),
    'model': 'gpt-4o',
    'temperature': 0.0,  # Deterministic output
    'max_tokens': 2000,
    'timeout': 60,  # 60 seconds timeout
}

# Vision extraction prompt template
VISION_EXTRACTION_PROMPT = """You are an expert in extracting structured data from PDF production records for medical cannabis cultivation.

Extract the following information from the provided PDF image:
- batch_id: Unique identifier for the batch
- temperature: Temperature in degrees Celsius
- humidity: Relative humidity in percentage
- ph_value: pH value of the nutrient solution
- light_intensity: Light intensity in lux
- operator_notes: Any handwritten or typed notes (include if present)
- signature: Operator signature (include if present)

Return the data in JSON format matching the BatchRecord schema. Be precise with numerical values and handle handwritten text carefully.

If any value is not clearly visible or ambiguous, use your best judgment but indicate uncertainty in the notes field.
"""

# Error handling configuration
ERROR_CONFIG = {
    'max_retries': 3,
    'retry_delay': 2,  # seconds
    'default_values': {
        'temperature': 22.5,
        'humidity': 50.0,
        'ph_value': 6.0,
        'light_intensity': 9000,
    }
}