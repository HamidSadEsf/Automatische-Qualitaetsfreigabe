"""Utility to generate dummy PDF batch records for testing."""

import fitz  # PyMuPDF
import random
from typing import Dict
from datetime import datetime
from ..config.gmp_limits import GMP_LIMITS

def generate_dummy_pdf(output_path: str, batch_data: Dict = None) -> str:
    """Generate a dummy PDF batch record with test data.

    Args:
        output_path: Path to save the generated PDF
        batch_data: Optional dictionary with batch data. If None, generates random data.

    Returns:
        Path to the generated PDF
    """
    # Create a new PDF document
    doc = fitz.open()

    # Add a page
    page = doc.new_page()

    # Set up basic layout
    page.set_media_box(fitz.Rect(0, 0, 612, 792))  # Letter size

    # Add title
    title = page.insert_text(
        fitz.Point(50, 50),
        "MEDICAL CANNABIS BATCH RECORD",
        fontsize=24,
        fontname="helv",
        color=(0, 0, 0),
        overwrite=True
    )

    # Generate batch data if not provided
    if batch_data is None:
        batch_data = generate_random_batch_data()

    # Add batch information
    y_pos = 100
    page.insert_text(fitz.Point(50, y_pos), f"Batch ID: {batch_data['batch_id']}", fontsize=14, fontname="helv")
    y_pos += 30
    page.insert_text(fitz.Point(50, y_pos), f"Date: {datetime.now().strftime('%Y-%m-%d')}", fontsize=14, fontname="helv")
    y_pos += 50

    # Add parameters table
    page.draw_rect(fitz.Rect(50, y_pos, 562, y_pos + 200), color=(0, 0, 0), width=1, fill=None)
    page.draw_rect(fitz.Rect(50, y_pos, 562, y_pos + 200), color=(0, 0, 0), width=1, fill=None)

    # Table header
    y_pos += 30
    page.insert_text(fitz.Point(70, y_pos), "Parameter", fontsize=12, fontname="helv", fontfile=None)
    page.insert_text(fitz.Point(250, y_pos), "Value", fontsize=12, fontname="helv", fontfile=None)
    page.insert_text(fitz.Point(350, y_pos), "Units", fontsize=12, fontname="helv", fontfile=None)
    page.insert_text(fitz.Point(450, y_pos), "GMP Limits", fontsize=12, fontname="helv", fontfile=None)

    # Table data
    y_pos += 40
    parameters = [
        ("Temperature", "temperature", "°C"),
        ("Humidity", "humidity", "%"),
        ("pH Value", "ph_value", ""),
        ("Light Intensity", "light_intensity", "lux")
    ]

    for param_name, param_key, units in parameters:
        value = batch_data[param_key]
        min_limit = GMP_LIMITS[f"{param_key}_min"]
        max_limit = GMP_LIMITS[f"{param_key}_max"]

        page.insert_text(fitz.Point(70, y_pos), param_name, fontsize=12, fontname="helv")
        page.insert_text(fitz.Point(250, y_pos), f"{value:.1f}", fontsize=12, fontname="helv")
        page.insert_text(fitz.Point(350, y_pos), units, fontsize=12, fontname="helv")
        page.insert_text(fitz.Point(450, y_pos), f"{min_limit:.1f} - {max_limit:.1f}", fontsize=12, fontname="helv")
        y_pos += 30

    # Add operator notes
    y_pos += 50
    page.insert_text(fitz.Point(50, y_pos), "Operator Notes:", fontsize=12, fontname="helv")
    y_pos += 20
    page.insert_textbox(fitz.Rect(50, y_pos, 562, y_pos + 100), batch_data.get('operator_notes', 'No notes'), fontsize=10, fontname="helv")

    # Add signature
    y_pos += 120
    page.insert_text(fitz.Point(50, y_pos), "Operator Signature:", fontsize=12, fontname="helv")
    y_pos += 20
    page.insert_textbox(fitz.Rect(50, y_pos, 562, y_pos + 50), batch_data.get('signature', '________________________'), fontsize=10, fontname="helv")

    # Save the PDF
    doc.save(output_path)
    doc.close()

    return output_path

def generate_random_batch_data() -> Dict:
    """Generate random batch data within GMP limits.

    Returns:
        Dictionary with random batch data
    """
    return {
        'batch_id': f"BATCH-{random.randint(1000, 9999)}-{datetime.now().strftime('%Y%m%d')}",
        'temperature': round(random.uniform(GMP_LIMITS['temperature_min'], GMP_LIMITS['temperature_max']), 1),
        'humidity': round(random.uniform(GMP_LIMITS['humidity_min'], GMP_LIMITS['humidity_max']), 1),
        'ph_value': round(random.uniform(GMP_LIMITS['ph_min'], GMP_LIMITS['ph_max']), 1),
        'light_intensity': round(random.uniform(GMP_LIMITS['light_intensity_min'], GMP_LIMITS['light_intensity_max']), 1),
        'operator_notes': f"Batch produced under controlled conditions. Temperature maintained at {random.uniform(20, 25):.1f}°C.",
        'signature': "John Doe"
    }

def generate_non_compliant_batch_data() -> Dict:
    """Generate batch data with values outside GMP limits for testing.

    Returns:
        Dictionary with non-compliant batch data
    """
    return {
        'batch_id': f"BATCH-NONCOMPLIANT-{random.randint(1000, 9999)}-{datetime.now().strftime('%Y%m%d')}",
        'temperature': round(random.uniform(15, 19) + random.uniform(26, 30), 1),  # Outside temp range
        'humidity': round(random.uniform(30, 40) + random.uniform(65, 75), 1),  # Outside humidity range
        'ph_value': round(random.uniform(4, 5) + random.uniform(9, 10), 1),  # Outside pH range
        'light_intensity': round(random.uniform(100, 200) + random.uniform(1500, 2000), 1),  # Outside light range
        'operator_notes': "Batch produced with some deviations from standard conditions.",
        'signature': "Jane Smith"
    }

def main():
    """Generate sample PDFs for testing."""
    # Generate compliant batch PDF
    compliant_data = generate_random_batch_data()
    generate_dummy_pdf("compliant_batch.pdf", compliant_data)
    print(f"Generated compliant batch PDF: compliant_batch.pdf")

    # Generate non-compliant batch PDF
    non_compliant_data = generate_non_compliant_batch_data()
    generate_dummy_pdf("non_compliant_batch.pdf", non_compliant_data)
    print(f"Generated non-compliant batch PDF: non_compliant_batch.pdf")

    print("\nSample batch data:")
    print(f"Compliant: {compliant_data}")
    print(f"Non-compliant: {non_compliant_data}")

if __name__ == "__main__":
    main()