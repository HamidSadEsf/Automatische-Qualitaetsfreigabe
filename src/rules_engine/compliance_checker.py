"""Rules engine for checking batch record compliance against GMP limits."""

import logging
from typing import Dict, Optional
from ..models.batch_record import BatchRecord
from ..config.gmp_limits import GMP_LIMITS, PARAMETER_DESCRIPTIONS

logger = logging.getLogger(__name__)

class ComplianceChecker:
    """Rules engine for checking batch record compliance."""

    def __init__(self):
        """Initialize the compliance checker with GMP limits."""
        self.gmp_limits = GMP_LIMITS
        logger.info("Compliance checker initialized with GMP limits")

    def check_compliance(self, batch_record: BatchRecord) -> Dict:
        """Check batch record compliance against GMP limits.

        Args:
            batch_record: BatchRecord object containing extracted data

        Returns:
            Dictionary with compliance status for each parameter
        """
        if not batch_record:
            logger.error("No batch record provided for compliance check")
            return {}

        logger.info(f"Checking compliance for batch {batch_record.batch_id}")

        compliance_results = {}

        # Check each parameter against GMP limits
        compliance_results['temperature'] = self._check_temperature(batch_record.temperature)
        compliance_results['humidity'] = self._check_humidity(batch_record.humidity)
        compliance_results['ph_value'] = self._check_ph(batch_record.ph_value)
        compliance_results['light_intensity'] = self._check_light_intensity(batch_record.light_intensity)

        # Overall compliance
        compliance_results['overall'] = all(compliance_results.values())

        logger.info(f"Compliance check complete. Overall: {compliance_results['overall']}")
        return compliance_results

    def _check_temperature(self, temperature: float) -> bool:
        """Check temperature compliance.

        Args:
            temperature: Temperature value in °C

        Returns:
            True if compliant, False otherwise
        """
        min_temp = self.gmp_limits['temperature_min']
        max_temp = self.gmp_limits['temperature_max']
        compliant = min_temp <= temperature <= max_temp

        if not compliant:
            logger.warning(f"Temperature {temperature}°C out of range [{min_temp}, {max_temp}]°C")

        return compliant

    def _check_humidity(self, humidity: float) -> bool:
        """Check humidity compliance.

        Args:
            humidity: Relative humidity in %

        Returns:
            True if compliant, False otherwise
        """
        min_humidity = self.gmp_limits['humidity_min']
        max_humidity = self.gmp_limits['humidity_max']
        compliant = min_humidity <= humidity <= max_humidity

        if not compliant:
            logger.warning(f"Humidity {humidity}% out of range [{min_humidity}, {max_humidity}]%")

        return compliant

    def _check_ph(self, ph_value: float) -> bool:
        """Check pH compliance.

        Args:
            ph_value: pH value

        Returns:
            True if compliant, False otherwise
        """
        min_ph = self.gmp_limits['ph_min']
        max_ph = self.gmp_limits['ph_max']
        compliant = min_ph <= ph_value <= max_ph

        if not compliant:
            logger.warning(f"pH {ph_value} out of range [{min_ph}, {max_ph}]")

        return compliant

    def _check_light_intensity(self, light_intensity: float) -> bool:
        """Check light intensity compliance.

        Args:
            light_intensity: Light intensity in lux

        Returns:
            True if compliant, False otherwise
        """
        min_light = self.gmp_limits['light_intensity_min']
        max_light = self.gmp_limits['light_intensity_max']
        compliant = min_light <= light_intensity <= max_light

        if not compliant:
            logger.warning(f"Light intensity {light_intensity} lux out of range [{min_light}, {max_light}] lux")

        return compliant

    def get_compliance_report(self, batch_record: BatchRecord) -> Dict:
        """Generate a detailed compliance report.

        Args:
            batch_record: BatchRecord object containing extracted data

        Returns:
            Dictionary with detailed compliance information
        """
        compliance_results = self.check_compliance(batch_record)

        report = {
            'batch_id': batch_record.batch_id,
            'compliance_status': compliance_results,
            'parameters': {},
            'overall_compliant': compliance_results['overall'],
            'warnings': []
        }

        # Add parameter details
        for param, description in PARAMETER_DESCRIPTIONS.items():
            value = getattr(batch_record, param)
            compliant = compliance_results[param]

            report['parameters'][param] = {
                'value': value,
                'description': description,
                'compliant': compliant,
                'min_limit': self.gmp_limits[f'{param}_min'],
                'max_limit': self.gmp_limits[f'{param}_max']
            }

            if not compliant:
                report['warnings'].append({
                    'parameter': param,
                    'value': value,
                    'limit': f"{self.gmp_limits[f'{param}_min']} - {self.gmp_limits[f'{param}_max']}"
                })

        return report

def check_batch_compliance(batch_record: Optional[BatchRecord]) -> Optional[Dict]:
    """Convenience function to check batch compliance.

    Args:
        batch_record: BatchRecord object or None

    Returns:
        Compliance report dictionary or None if no batch record provided
    """
    if not batch_record:
        logger.error("No batch record provided for compliance check")
        return None

    checker = ComplianceChecker()
    return checker.get_compliance_report(batch_record)