"""Unit tests for the compliance checker."""

import pytest
from src.models.batch_record import BatchRecord
from src.rules_engine.compliance_checker import ComplianceChecker
from src.config.gmp_limits import GMP_LIMITS

@pytest.fixture
def checker():
    """Create a compliance checker instance."""
    return ComplianceChecker()

@pytest.fixture
def compliant_batch():
    """Create a compliant batch record."""
    return BatchRecord(
        batch_id="TEST-BATCH-001",
        temperature=22.5,
        humidity=50.0,
        ph_value=7.0,
        light_intensity=800.0,
        operator_notes="Test batch",
        signature="Test User"
    )

@pytest.fixture
def non_compliant_batch():
    """Create a non-compliant batch record."""
    return BatchRecord(
        batch_id="TEST-BATCH-002",
        temperature=18.0,  # Below min
        humidity=70.0,     # Above max
        ph_value=5.5,      # Below min
        light_intensity=1500.0,  # Above max
        operator_notes="Test batch",
        signature="Test User"
    )

def test_compliant_batch(checker, compliant_batch):
    """Test that a compliant batch passes all checks."""
    result = checker.check_compliance(compliant_batch)

    assert result['temperature'] is True
    assert result['humidity'] is True
    assert result['ph_value'] is True
    assert result['light_intensity'] is True
    assert result['overall'] is True

def test_non_compliant_batch(checker, non_compliant_batch):
    """Test that a non-compliant batch fails checks."""
    result = checker.check_compliance(non_compliant_batch)

    assert result['temperature'] is False
    assert result['humidity'] is False
    assert result['ph_value'] is False
    assert result['light_intensity'] is False
    assert result['overall'] is False

def test_boundary_values(checker):
    """Test boundary values for each parameter."""
    # Test temperature boundaries
    assert checker._check_temperature(GMP_LIMITS['temperature_min']) is True
    assert checker._check_temperature(GMP_LIMITS['temperature_max']) is True
    assert checker._check_temperature(GMP_LIMITS['temperature_min'] - 0.1) is False
    assert checker._check_temperature(GMP_LIMITS['temperature_max'] + 0.1) is False

    # Test humidity boundaries
    assert checker._check_humidity(GMP_LIMITS['humidity_min']) is True
    assert checker._check_humidity(GMP_LIMITS['humidity_max']) is True
    assert checker._check_humidity(GMP_LIMITS['humidity_min'] - 0.1) is False
    assert checker._check_humidity(GMP_LIMITS['humidity_max'] + 0.1) is False

    # Test pH boundaries
    assert checker._check_ph(GMP_LIMITS['ph_min']) is True
    assert checker._check_ph(GMP_LIMITS['ph_max']) is True
    assert checker._check_ph(GMP_LIMITS['ph_min'] - 0.1) is False
    assert checker._check_ph(GMP_LIMITS['ph_max'] + 0.1) is False

    # Test light intensity boundaries
    assert checker._check_light_intensity(GMP_LIMITS['light_intensity_min']) is True
    assert checker._check_light_intensity(GMP_LIMITS['light_intensity_max']) is True
    assert checker._check_light_intensity(GMP_LIMITS['light_intensity_min'] - 0.1) is False
    assert checker._check_light_intensity(GMP_LIMITS['light_intensity_max'] + 0.1) is False

def test_compliance_report(checker, compliant_batch):
    """Test that compliance report contains expected structure."""
    report = checker.get_compliance_report(compliant_batch)

    assert 'batch_id' in report
    assert 'compliance_status' in report
    assert 'parameters' in report
    assert 'overall_compliant' in report
    assert 'warnings' in report

    assert report['batch_id'] == compliant_batch.batch_id
    assert report['overall_compliant'] is True
    assert len(report['warnings']) == 0

    # Check parameters structure
    for param in ['temperature', 'humidity', 'ph_value', 'light_intensity']:
        assert param in report['parameters']
        assert 'value' in report['parameters'][param]
        assert 'description' in report['parameters'][param]
        assert 'compliant' in report['parameters'][param]
        assert 'min_limit' in report['parameters'][param]
        assert 'max_limit' in report['parameters'][param]

def test_none_batch_record(checker):
    """Test that None batch record returns None."""
    result = checker.get_compliance_report(None)
    assert result is None