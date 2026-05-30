# 📚 API Reference

## Overview

This document provides a comprehensive reference for the Quality Release Automation System API endpoints, data models, and integration points.

## API Endpoints

### Web Application Endpoints

| Endpoint | Method | Description | Response |
|----------|---|-----|-----|
| `/` | GET | Main dashboard | HTML |
| `/upload` | POST | Upload PDF batch record | JSON |
| `/extract` | POST | Extract data from PDF | JSON |
| `/check` | POST | Check compliance | JSON |
| `/approve` | POST | Approve batch | JSON |
| `/export` | GET | Export audit trail | PDF/JSON |

### Internal API Structure

```python
# src/dashboard/app.py
def upload_pdf():
    """Handle PDF upload from user"""
    return process_upload()

def extract_data(pdf_path):
    """Extract structured data from PDF"""
    return openai_extractor.extract(pdf_path)

def check_compliance(data):
    """Check compliance against GMP limits"""
    return compliance_checker.check(data)

def approve_batch(batch_id, user):
    """Record human approval"""
    return audit_trail.record_approval(batch_id, user)
```

## Data Models

### BatchRecord Model

```python
# src/models/batch_record.py
from pydantic import BaseModel
from typing import Optional
from datetime import datetime

class BatchRecord(BaseModel):
    """Pydantic model for batch record data"""
    batch_id: str
    date: datetime
    temperature: float
    humidity: float
    ph_value: float
    light_intensity: float
    extraction_timestamp: datetime
    compliance_status: dict
    approved: bool = False
    approved_by: Optional[str] = None
    approval_timestamp: Optional[datetime] = None
```

### ComplianceResult Model

```python
# src/models/compliance_result.py
from pydantic import BaseModel
from typing import Dict

class ComplianceResult(BaseModel):
    """Result of compliance checking"""
    is_compliant: bool
    details: Dict[str, bool]
    non_compliant_parameters: list
    compliance_score: float
```

### AuditTrailEntry Model

```python
# src/models/audit_trail.py
from pydantic import BaseModel
from datetime import datetime

class AuditTrailEntry(BaseModel):
    """Entry in the audit trail"""
    timestamp: datetime
    action: str
    user: str
    batch_id: str
    details: dict
    status: str
```

## OpenAI API Integration

### Structured Outputs Configuration

```python
# src/extraction/openai_extractor.py
from langchain_openai import ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StructuredOutputParser
from pydantic import BaseModel, Field

class BatchRecordExtraction(BaseModel):
    """Structured output schema for OpenAI extraction"""
    batch_id: str = Field(description="Unique batch identifier")
    date: str = Field(description="Date of production in YYYY-MM-DD format")
    temperature: float = Field(description="Temperature in Celsius")
    humidity: float = Field(description="Humidity percentage")
    ph_value: float = Field(description="pH value")
    light_intensity: float = Field(description="Light intensity in lux")

# Configure OpenAI with structured outputs
model = ChatOpenAI(
    model="gpt-4o",
    temperature=0.0,  # Deterministic output
    max_retries=3
)

prompt = ChatPromptTemplate.from_template("""
Extract the following information from the PDF batch record:
{batch_record_schema}

PDF content: {pdf_content}
""")

chain = prompt | model | StructuredOutputParser.from_pydantic(BatchRecordExtraction)
```

### API Response Format

```json
{
  "batch_id": "BATCH-2024-001",
  "date": "2024-05-25",
  "temperature": 22.5,
  "humidity": 55.0,
  "ph_value": 6.8,
  "light_intensity": 850.0
}
```

## Rules Engine API

### Compliance Checking

```python
# src/rules_engine/compliance_checker.py
def check_compliance(batch_record: BatchRecord) -> ComplianceResult:
    """
    Check compliance against GMP limits

    Args:
        batch_record: BatchRecord object with extracted data

    Returns:
        ComplianceResult object with compliance status
    """
    limits = get_gmp_limits()
    results = {}

    # Check each parameter
    results['temperature'] = check_parameter(
        batch_record.temperature,
        limits.temperature.min,
        limits.temperature.max
    )

    results['humidity'] = check_parameter(
        batch_record.humidity,
        limits.humidity.min,
        limits.humidity.max
    )

    results['ph_value'] = check_parameter(
        batch_record.ph_value,
        limits.ph_value.min,
        limits.ph_value.max
    )

    results['light_intensity'] = check_parameter(
        batch_record.light_intensity,
        limits.light_intensity.min,
        limits.light_intensity.max
    )

    # Calculate overall compliance
    is_compliant = all(results.values())
    compliance_score = sum(results.values()) / len(results)

    return ComplianceResult(
        is_compliant=is_compliant,
        details=results,
        non_compliant_parameters=[
            k for k, v in results.items() if not v
        ],
        compliance_score=compliance_score
    )
```

### GMP Limits Configuration

```python
# src/config/gmp_limits.py
from pydantic import BaseModel

class TemperatureLimits(BaseModel):
    min: float = 18.0
    max: float = 26.0

class HumidityLimits(BaseModel):
    min: float = 40.0
    max: float = 60.0

class PHValueLimits(BaseModel):
    min: float = 6.0
    max: float = 8.0

class LightIntensityLimits(BaseModel):
    min: float = 500.0
    max: float = 1200.0

class GMPLimits(BaseModel):
    temperature: TemperatureLimits = TemperatureLimits()
    humidity: HumidityLimits = HumidityLimits()
    ph_value: PHValueLimits = PHValueLimits()
    light_intensity: LightIntensityLimits = LightIntensityLimits()
```

## Integration Points

### PDF Processing Pipeline

```python
# src/extraction/pdf_to_image.py
def pdf_to_images(pdf_path: str) -> list:
    """
    Convert PDF to images for vision-based processing

    Args:
        pdf_path: Path to PDF file

    Returns:
        List of image paths
    """
    doc = fitz.open(pdf_path)
    images = []

    for i, page in enumerate(doc):
        pix = page.get_pixmap()
        img_path = f"temp/page_{i}.png"
        pix.save(img_path)
        images.append(img_path)

    return images
```

### Audit Trail Management

```python
# src/utils/audit_trail.py
class AuditTrail:
    """Manage audit trail for regulatory compliance"""

    def __init__(self):
        self.entries = []

    def record_extraction(self, batch_id: str, user: str) -> AuditTrailEntry:
        """Record data extraction event"""
        entry = AuditTrailEntry(
            timestamp=datetime.now(),
            action="data_extraction",
            user=user,
            batch_id=batch_id,
            details={},
            status="success"
        )
        self.entries.append(entry)
        return entry

    def record_compliance_check(self, batch_id: str, result: ComplianceResult) -> AuditTrailEntry:
        """Record compliance check event"""
        entry = AuditTrailEntry(
            timestamp=datetime.now(),
            action="compliance_check",
            user="system",
            batch_id=batch_id,
            details={
                "is_compliant": result.is_compliant,
                "compliance_score": result.compliance_score
            },
            status="success" if result.is_compliant else "warning"
        )
        self.entries.append(entry)
        return entry

    def record_approval(self, batch_id: str, user: str) -> AuditTrailEntry:
        """Record human approval event"""
        entry = AuditTrailEntry(
            timestamp=datetime.now(),
            action="human_approval",
            user=user,
            batch_id=batch_id,
            details={},
            status="success"
        )
        self.entries.append(entry)
        return entry

    def export_to_json(self) -> str:
        """Export audit trail to JSON"""
        return json.dumps([entry.dict() for entry in self.entries])
```

## Error Handling

### Standard Error Responses

```python
# src/utils/errors.py
from pydantic import BaseModel

class APIError(BaseModel):
    """Standard API error response"""
    error: str
    code: str
    details: dict
    timestamp: datetime

ERROR_CODES = {
    "invalid_pdf": "ERR_PDF_INVALID",
    "extraction_failed": "ERR_EXTRACTION_FAILED",
    "compliance_check_failed": "ERR_COMPLIANCE_FAILED",
    "approval_required": "ERR_APPROVAL_REQUIRED",
    "openai_api_error": "ERR_OPENAI_API"
}
```

### Error Response Examples

```json
{
  "error": "Invalid PDF format",
  "code": "ERR_PDF_INVALID",
  "details": {
    "message": "PDF could not be processed",
    "suggested_action": "Check PDF format and try again"
  },
  "timestamp": "2024-05-25T14:30:00Z"
}
```

## Webhook Integration

### Webhook Configuration

```python
# src/dashboard/webhooks.py
def send_webhook(event: str, data: dict):
    """
    Send webhook notification

    Args:
        event: Event type (extraction_complete, compliance_check, approval)
        data: Event data
    """
    webhook_url = os.getenv("WEBHOOK_URL")
    if not webhook_url:
        return

    payload = {
        "event": event,
        "data": data,
        "timestamp": datetime.now().isoformat()
    }

    requests.post(
        webhook_url,
        json=payload,
        headers={"Content-Type": "application/json"}
    )
```

### Webhook Events

| Event | Trigger | Payload |
|---|---|---|
| `extraction_complete` | Data extracted from PDF | `{batch_id, extracted_data}` |
| `compliance_check` | Compliance check completed | `{batch_id, compliance_result}` |
| `approval` | Batch approved | `{batch_id, user}` |
| `rejection` | Batch rejected | `{batch_id, user, reason}` |

## Testing API

### Unit Test Examples

```python
# src/tests/test_api.py
def test_batch_record_model():
    """Test BatchRecord Pydantic model"""
    data = {
        "batch_id": "TEST-001",
        "date": "2024-05-25",
        "temperature": 22.5,
        "humidity": 55.0,
        "ph_value": 6.8,
        "light_intensity": 850.0
    }
    record = BatchRecord(**data)
    assert record.batch_id == "TEST-001"
    assert record.temperature == 22.5

def test_compliance_checker():
    """Test compliance checking logic"""
    record = BatchRecord(
        batch_id="TEST-001",
        date="2024-05-25",
        temperature=22.5,
        humidity=55.0,
        ph_value=6.8,
        light_intensity=850.0
    )
    result = check_compliance(record)
    assert result.is_compliant == True
    assert result.compliance_score == 1.0
```

### Integration Test Examples

```python
# src/tests/test_integration.py
def test_pdf_extraction_pipeline():
    """Test end-to-end PDF extraction"""
    pdf_path = "test_data/sample.pdf"
    images = pdf_to_images(pdf_path)
    assert len(images) > 0

    extraction = extract_data(pdf_path)
    assert "batch_id" in extraction
    assert "temperature" in extraction

def test_compliance_workflow():
    """Test complete compliance workflow"""
    pdf_path = "test_data/compliant.pdf"
    extraction = extract_data(pdf_path)
    record = BatchRecord(**extraction)
    result = check_compliance(record)
    assert result.is_compliant == True
```

## Rate Limiting

### API Rate Limits

| Endpoint | Rate Limit | Reset Period |
|---|---|---|
| `/upload` | 10 requests/minute | 60 seconds |
| `/extract` | 5 requests/minute | 60 seconds |
| `/check` | 20 requests/minute | 60 seconds |
| `/approve` | 10 requests/minute | 60 seconds |

### Rate Limit Headers

```http
HTTP/1.1 429 Too Many Requests
Content-Type: application/json
X-RateLimit-Limit: 10
X-RateLimit-Remaining: 0
X-RateLimit-Reset: 60

{
  "error": "Rate limit exceeded",
  "code": "ERR_RATE_LIMIT",
  "details": {
    "reset_after": 60
  }
}
```

## Versioning

### API Versioning Strategy

- **Version Format**: `v1`, `v2`, etc.
- **Location**: URL path prefix
- **Current Version**: `v1`

### Versioned Endpoints

```python
# src/dashboard/app.py
@st.experimental_memo
def get_api_version():
    """Get current API version"""
    return "v1"

def api_endpoint(path):
    """Decorate endpoint with version"""
    version = get_api_version()
    return f"/{version}{path}"
```

## Authentication

### Authentication Methods

| Method | Description | Scope |
|---|---|---|
| **Session-based** | Streamlit built-in auth | Development |
| **API Key** | Header-based authentication | Production |
| **OAuth2** | External identity provider | Enterprise |

### Authentication Headers

```http
Authorization: Bearer <api_key>
```

## CORS Configuration

### CORS Settings

```python
# src/dashboard/app.py
@st.experimental_memo
def get_cors_origins():
    """Get allowed CORS origins"""
    return [
        "http://localhost:3000",
        "https://app.qualityrelease.com",
        "https://api.qualityrelease.com"
    ]
```

## Performance Metrics

### API Performance Metrics

| Metric | Target | Current |
|---|---|---|
| PDF Upload | < 5 seconds | ~2 seconds |
| Data Extraction | < 30 seconds | ~15-20 seconds |
| Compliance Check | < 1 second | ~50-100ms |
| Approval Process | < 2 seconds | ~100ms |

### Monitoring Endpoints

```python
# src/dashboard/metrics.py
def get_metrics():
    """Get API performance metrics"""
    return {
        "pdf_processing_time": pdf_processing_time._value.get(),
        "compliance_check_time": compliance_check_time._value.get(),
        "extraction_success": extraction_success._value.get(),
        "extraction_failure": extraction_failure._value.get(),
        "total_requests": total_requests._value.get()
    }
```

## Conclusion

This API reference provides comprehensive documentation for all integration points in the Quality Release Automation System. The modular design and clear interfaces enable easy integration with existing systems and future enhancements.