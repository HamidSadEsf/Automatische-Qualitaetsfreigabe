"""Pydantic model for batch record data extraction from PDFs."""

from pydantic import BaseModel
from typing import Optional

class BatchRecord(BaseModel):
    """Model for structured batch record data extracted from PDFs.

    This model defines the schema for the OpenAI vision model's structured output.
    All fields are required except operator_notes and signature which may not be present
    in all batch records.
    """

    batch_id: str
    """Unique identifier for the batch record."""

    temperature: float
    """Temperature in degrees Celsius."""

    humidity: float
    """Relative humidity in percentage."""

    ph_value: float
    """pH value of the nutrient solution."""

    light_intensity: float
    """Light intensity in lux."""

    operator_notes: Optional[str] = None
    """Handwritten or typed notes from the operator. May contain special characters."""

    signature: Optional[str] = None
    """Operator signature. May be handwritten or typed."""

    def compliance_status(self, gmp_limits: dict) -> dict:
        """Check compliance against GMP limits.

        Args:
            gmp_limits: Dictionary containing min/max values for each parameter

        Returns:
            Dictionary with compliance status for each parameter
        """
        status = {}

        # Check temperature
        temp_min = gmp_limits.get('temperature_min', 20.0)
        temp_max = gmp_limits.get('temperature_max', 25.0)
        status['temperature'] = temp_min <= self.temperature <= temp_max

        # Check humidity
        humidity_min = gmp_limits.get('humidity_min', 40)
        humidity_max = gmp_limits.get('humidity_max', 60)
        status['humidity'] = humidity_min <= self.humidity <= humidity_max

        # Check pH
        ph_min = gmp_limits.get('ph_min', 5.5)
        ph_max = gmp_limits.get('ph_max', 6.5)
        status['ph_value'] = ph_min <= self.ph_value <= ph_max

        # Check light intensity
        light_min = gmp_limits.get('light_intensity_min', 8000)
        light_max = gmp_limits.get('light_intensity_max', 10000)
        status['light_intensity'] = light_min <= self.light_intensity <= light_max

        return status

    def overall_compliance(self, gmp_limits: dict) -> bool:
        """Check if all parameters are within GMP limits.

        Args:
            gmp_limits: Dictionary containing min/max values for each parameter

        Returns:
            True if all parameters are compliant, False otherwise
        """
        status = self.compliance_status(gmp_limits)
        return all(status.values())