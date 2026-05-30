# 🚀 Deployment Guide

## Overview

This guide provides step-by-step instructions for deploying the Quality Release Automation System in development, staging, and production environments.

## Prerequisites

### System Requirements

| Component | Requirements |
|-----------|--------------|
| **Operating System** | macOS, Linux, or Windows |
| **Python** | 3.10 or higher |
| **Memory** | 8GB RAM minimum |
| **Storage** | 5GB free disk space |
| **Network** | Internet access for OpenAI API |

### Software Dependencies

```bash
# Required system packages
sudo apt-get update
sudo apt-get install -y python3-pip python3-venv
```

## Development Deployment

### Step 1: Clone Repository

```bash
git clone https://github.com/yourusername/quality-release-automation.git
cd quality-release-automation
```

### Step 2: Set Up Virtual Environment

```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\\Scripts\\activate
```

### Step 3: Install Dependencies

```bash
pip install -r requirements.txt
```

### Step 4: Configure Environment

Create `.env` file:

```bash
echo "OPENAI_API_KEY=your_api_key_here" > .env
echo "STREAMLIT_SERVER_PORT=8501" >> .env
echo "STREAMLIT_SERVER_ADDRESS=0.0.0.0" >> .env
```

### Step 5: Run Application

```bash
streamlit run src/dashboard/app.py --server.port 8501
```

Access at: `http://localhost:8501`

## Staging Deployment

### Docker Containerization

#### Build Docker Image

```bash
docker build -t quality-release-automation:latest .
```

#### Run Container

```bash
docker run -p 8501:8501 \
  -e OPENAI_API_KEY=your_api_key \
  -v $(pwd)/assets:/app/assets \
  quality-release-automation:latest
```

### Kubernetes Deployment (Optional)

#### Deploy to Minikube

```bash
minikube start
kubectl apply -f k8s/
kubectl port-forward service/quality-release-service 8501:80
```

## Production Deployment

### Infrastructure Requirements

- **Cloud Provider**: AWS, GCP, or Azure
- **Compute**: t3.medium instance or equivalent
- **Database**: PostgreSQL for audit trails (future)
- **Monitoring**: Prometheus + Grafana
- **Logging**: ELK Stack or Cloud Logging

### Step 1: Infrastructure as Code

```bash
# Using Terraform
terraform init
terraform apply -auto-approve
```

### Step 2: CI/CD Pipeline

```yaml
# .github/workflows/deploy.yml
name: Deploy to Production

on:
  push:
    branches: [ main ]

jobs:
  deploy:
    runs-on: ubuntu-latest
    steps:
    - uses: actions/checkout@v2
    - name: Build Docker image
      run: docker build -t quality-release-automation:${{ github.sha }} .
    - name: Push to ECR
      run: |
        aws ecr get-login-password | docker login --username AWS --password-stdin ${{ secrets.AWS_ACCOUNT_ID }}.dkr.ecr.${{ secrets.AWS_REGION }}.amazonaws.com
        docker tag quality-release-automation:${{ github.sha }} ${{ secrets.AWS_ACCOUNT_ID }}.dkr.ecr.${{ secrets.AWS_REGION }}.amazonaws.com/quality-release-automation:${{ github.sha }}
        docker push ${{ secrets.AWS_ACCOUNT_ID }}.dkr.ecr.${{ secrets.AWS_REGION }}.amazonaws.com/quality-release-automation:${{ github.sha }}
    - name: Deploy to ECS
      run: |
        aws ecs update-service --cluster production --service quality-release-service --force-new-deployment
```

### Step 3: Blue-Green Deployment

```bash
# Deploy new version
kubectl apply -f k8s/production-new.yaml

# Test new version
kubectl port-forward service/quality-release-new 8502:80

# Switch traffic
kubectl apply -f k8s/production-traffic-switch.yaml
```

## Configuration Management

### Environment-Specific Configurations

| Environment | Configuration File |
|-------------|-------------------|
| Development | `.env` |
| Staging | `config/staging.yaml` |
| Production | `config/production.yaml` |

### Configuration Template

```yaml
# config/template.yaml
openai:
  api_key: ${OPENAI_API_KEY}
  model: gpt-4o
  max_retries: 3

gmp_limits:
  temperature:
    min: 18.0
    max: 26.0
  humidity:
    min: 40.0
    max: 60.0
  ph_value:
    min: 6.0
    max: 8.0
  light_intensity:
    min: 500.0
    max: 1200.0

streamlit:
  port: 8501
  address: 0.0.0.0
  theme: light
```

## Monitoring and Logging

### Prometheus Metrics

```python
# src/dashboard/metrics.py
from prometheus_client import start_http_server, Counter, Gauge

# Metrics
pdf_processing_time = Gauge('pdf_processing_time_seconds', 'Time to process PDF')
compliance_check_time = Gauge('compliance_check_time_seconds', 'Time to check compliance')
extraction_success = Counter('extraction_success_total', 'Successful extractions')
extraction_failure = Counter('extraction_failure_total', 'Failed extractions')
```

### Cloud Logging Setup

```bash
# Google Cloud Logging
gcloud logging sinks create quality-release-sink \
  cloud-logging.googleapis.com/syslog \
  --log-filter='resource.type="global"'
```

## Security Best Practices

### API Key Management

- Use AWS Secrets Manager or HashiCorp Vault
- Rotate keys every 90 days
- Restrict API key permissions

### Network Security

```bash
# Security Group Rules
ingress:
  - from_port: 8501
    to_port: 8501
    protocol: tcp
    cidr_blocks: [0.0.0.0/0]
  - from_port: 443
    to_port: 443
    protocol: tcp
    cidr_blocks: [0.0.0.0/0]
egress:
  - from_port: 0
    to_port: 0
    protocol: -1
    cidr_blocks: [0.0.0.0/0]
```

### IAM Roles

```json
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Effect": "Allow",
      "Action": [
        "ecr:GetAuthorizationToken",
        "ecr:BatchCheckLayerAvailability",
        "ecr:GetDownloadUrlForLayer",
        "ecr:BatchGetImage"
      ],
      "Resource": "*"
    }
  ]
}
```

## Performance Optimization

### Caching Strategy

```python
# src/utils/cache.py
from functools import lru_cache

@lru_cache(maxsize=100)
def get_gmp_limits():
    """Cache GMP limits to avoid repeated file reads"""
    return load_gmp_limits_from_config()
```

### Load Testing

```bash
# Using Locust
locust -f locustfile.py --host=http://localhost:8501
```

### Locust Test Script

```python
from locust import HttpUser, task, between

class QualityReleaseUser(HttpUser):
    wait_time = between(1, 5)

    @task
    def upload_pdf(self):
        with open("test_batch.pdf", "rb") as f:
            self.client.post("/upload", files={"file": f})
```

## Rollback Procedures

### Manual Rollback

```bash
# Step 1: Identify previous deployment
git log --oneline -10

# Step 2: Checkout previous version
git checkout <previous-commit-hash>

# Step 3: Redeploy
docker build -t quality-release-automation:rollback .
docker push quality-release-automation:rollback
kubectl set image deployment/quality-release-deployment quality-release-automation=quality-release-automation:rollback
```

### Automated Rollback

```yaml
# .github/workflows/rollback.yml
name: Rollback

on:
  workflow_dispatch:
    inputs:
      version:
        description: 'Version to rollback to'
        required: true

jobs:
  rollback:
    runs-on: ubuntu-latest
    steps:
    - uses: actions/checkout@v2
    - name: Rollback
      run: |
        docker pull quality-release-automation:${{ github.event.inputs.version }}
        kubectl set image deployment/quality-release-deployment quality-release-automation=quality-release-automation:${{ github.event.inputs.version }}
```

## Maintenance Schedule

| Task | Frequency | Responsible |
|------|-----------|-------------|
| Dependency updates | Weekly | DevOps |
| Security patches | Monthly | Security Team |
| Performance tuning | Quarterly | DevOps |
| GMP limits review | Quarterly | QA Team |
| Full system backup | Daily | DevOps |

## Troubleshooting

### Common Issues

| Issue | Solution |
|-------|----------|
| **OpenAI API errors** | Check API key, quota, and model availability |
| **PDF processing failures** | Verify PDF format and content structure |
| **Compliance check failures** | Review GMP limits configuration |
| **Streamlit connection issues** | Check port availability and firewall rules |

### Debugging Commands

```bash
# Check running containers
docker ps

# View logs
docker logs quality-release-automation

# Test OpenAI API
python -c "from openai import OpenAI; client = OpenAI(); print(client.models.list())"

# Validate PDF
python -c "import fitz; doc = fitz.open('test.pdf'); print(len(doc))"
```

## Support and Documentation

### User Documentation

- [User Guide](docs/user-guide.md)
- [FAQ](docs/faq.md)
- [Troubleshooting](docs/troubleshooting.md)

### Technical Documentation

- [API Reference](docs/api_reference.md)
- [Architecture](docs/architecture.md)
- [Security](docs/security.md)

### Contact Support

For production issues:
- **Email**: support@qualityrelease.com
- **Phone**: +1 (555) 123-4567
- **Slack**: #quality-release-support

## Conclusion

This deployment guide provides comprehensive instructions for deploying the Quality Release Automation System across different environments. The modular architecture allows for flexible deployment options while maintaining regulatory compliance and performance standards.