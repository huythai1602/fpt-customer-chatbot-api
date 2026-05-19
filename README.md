# FPT Customer Chatbot FastAPI on AWS

## 1. Project Overview

This project is a FastAPI backend for customer support workflows. It provides JWT authentication, user profile access, ticket management, booking management, chatbot integration, and AWS S3 file uploads.

The application is prepared for the final exam architecture:

- FastAPI runs in Docker on an Amazon EC2 instance.
- PostgreSQL data is stored in Amazon RDS.
- Uploaded files are stored in Amazon S3.
- AWS IAM credentials authorize S3 access and AWS CLI verification.
- GitHub Actions deploys by SSHing into EC2, pulling the latest code, rebuilding the Docker image on EC2, and restarting the container.

## 2. Architecture Diagram

```mermaid
flowchart LR
    GH[GitHub Actions] -->|SSH deploy| EC2[EC2 Instance]
    EC2 -->|docker compose up --build| API[FastAPI Docker Container]
    API -->|SQLAlchemy asyncpg| RDS[(Amazon RDS PostgreSQL)]
    API -->|boto3 upload_fileobj| S3[(Amazon S3 Bucket)]
    IAM[IAM User fastapi-deployer] --> EC2
    IAM --> S3
    IAM --> RDS
```

## 3. Prerequisites

- AWS account with access to IAM, EC2, RDS, S3, and security groups
- AWS CLI configured locally
- GitHub repository containing this folder as the repository root
- Docker and Docker Compose installed locally for testing
- EC2 key pair for SSH access

## 4. Local Development Setup

Create a local `.env` from the template:

```bash
cp .env.example .env
```

For local development against Amazon RDS, set:

```env
DATABASE_URL=postgresql+asyncpg://postgres:<PASSWORD>@fastapi-db.cx86yca64w65.ap-southeast-1.rds.amazonaws.com:5432/fastapi_prod
S3_BUCKET_NAME=fastapi-app-files-thaiph18
AWS_REGION=ap-southeast-1
```

Install dependencies and run migrations:

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
alembic upgrade head
uvicorn main:app --reload
```

Run tests:

```bash
pytest -q
```

Run with Docker locally:

```bash
docker build -t fastapi-chatbot-api:local .
docker run --env-file .env -p 8000:8000 fastapi-chatbot-api:local
```

Or run with Docker Compose:

```bash
docker compose up --build
docker compose down
docker logs -f fastapi-chatbot-api
```

The `.env` file is excluded from the image by `.dockerignore`. For local S3 testing, provide AWS credentials through environment variables in `.env` or mount your local AWS CLI credentials into the container:

```bash
docker run --env-file .env -v ~/.aws:/home/appuser/.aws:ro -p 8000:8000 fastapi-chatbot-api:local
```

Verify the running container:

```bash
curl http://127.0.0.1:8000/health
curl http://127.0.0.1:8000/docs
```

Open in the browser:

- `http://127.0.0.1:8000/docs`
- `http://127.0.0.1:8000/health`

Docker best practices applied:

- Multi-stage build: the `builder` stage installs dependencies into `/opt/venv`, while the `runtime` stage copies only the virtual environment and app source.
- Layer caching: `requirements.txt` is copied and installed before app source, so Docker reuses dependency layers when only application code changes.
- Smaller runtime image: build-time pip upgrade and wheel setup stay in the builder stage; the runtime stage avoids unnecessary OS packages.
- Security: the container runs as non-root `appuser`, `.env` is ignored by `.dockerignore`, and secrets are supplied through `--env-file` or environment variables.
- Healthcheck: Docker and Compose check `http://localhost:8000/health`.

Part 4 screenshot checklist:

- `Dockerfile`
- `docker-compose.yml`
- Terminal output from `docker build -t fastapi-chatbot-api:local .`
- Terminal output from `docker compose up --build` or `docker compose ps`
- Browser showing `http://127.0.0.1:8000/docs` or `http://127.0.0.1:8000/health`

## 5. AWS Resources

### IAM

Create an IAM user named `fastapi-deployer` with programmatic access. Attach least-privilege permissions for the exam services:

- EC2: `ec2:DescribeInstances`, `ec2:StartInstances`, `ec2:StopInstances`
- S3: `s3:GetObject`, `s3:PutObject`, `s3:DeleteObject`, `s3:ListBucket`
- RDS: `rds:DescribeDBInstances`, `rds:Connect`

Verify locally:

```bash
aws sts get-caller-identity
```

### RDS PostgreSQL

Create an RDS PostgreSQL instance:

- Engine: PostgreSQL 15.x
- Instance class: `db.t3.micro`
- Storage: 20 GB gp2
- DB instance ID: `fastapi-db`
- Master username: `postgres`
- Database name: `fastapi_prod`
- Public accessibility: Yes for development only
- Security group: allow PostgreSQL TCP `5432` from your local IP and EC2 security group

Production `DATABASE_URL` format:

```env
DATABASE_URL=postgresql+asyncpg://postgres:<PASSWORD>@fastapi-db.cx86yca64w65.ap-southeast-1.rds.amazonaws.com:5432/fastapi_prod
```

Task 2.2 database configuration is implemented in `db.py`. It reads `DATABASE_URL` from environment variables and supports both local SQLite and Amazon RDS PostgreSQL through SQLAlchemy async engines.

Apply schema to RDS:

```bash
alembic upgrade head
```

Test the RDS connection from your local machine for Task 2.3:

```bash
python scripts/test_rds_connection.py
```

Expected successful output:

```text
Database connection: OK
Database URL: postgresql+asyncpg://postgres:****@fastapi-db.cx86yca64w65.ap-southeast-1.rds.amazonaws.com:5432/fastapi_prod
Dialect: postgresql
SELECT version(): PostgreSQL 15.x ...
```

### S3

Create an S3 bucket:

- Bucket name: `fastapi-app-files-<your-id>`
- Region: `ap-southeast-1`
- Block public access: Enabled
- Versioning: Enabled optional

The upload endpoint stores files through boto3. It does not make objects public and does not generate public URLs.

```bash
curl -X POST http://localhost:8000/files/upload \
  -F "file=@sample.pdf"
```

Response example:

```json
{
  "message": "File uploaded successfully",
  "bucket": "fastapi-app-files-thaiph18",
  "key": "uploads/2a1746ad-5e08-4e43-987d-016e8b8a731f_sample.pdf",
  "filename": "sample.pdf",
  "content_type": "application/pdf"
}
```

To test for the Part 3 screenshot:

1. Run `uvicorn main:app --reload`.
2. Open `http://localhost:8000/docs`.
3. Expand `POST /files/upload`.
4. Upload any small file.
5. Open the S3 bucket `fastapi-app-files-thaiph18` and verify the object appears under the `uploads/` prefix.

### EC2

Launch an EC2 instance:

- AMI: Ubuntu 22.04 or Amazon Linux 2023
- Instance type: `t2.micro`
- Storage: 8 GB gp3
- Security group inbound rules: SSH `22`, HTTP `80`, Custom TCP `8000`

Install Docker on Ubuntu 22.04:

```bash
sudo apt update
sudo apt install -y git docker.io docker-compose-plugin
sudo usermod -aG docker ubuntu
newgrp docker
```

Clone the repository on EC2:

```bash
git clone <your-github-repo-url> ~/fpt-customer-chatbot-api
cd ~/fpt-customer-chatbot-api
cp .env.example .env
nano .env
docker compose up -d --build
docker compose ps
```

Verify:

```bash
curl http://<ec2-public-ip>:8000/
curl http://<ec2-public-ip>:8000/docs
```

## 6. Environment Variables

| Variable | Required | Description |
|---|---:|---|
| `DATABASE_URL` | Yes | RDS PostgreSQL async URL or local SQLite URL |
| `SECRET_KEY` | Yes | JWT signing secret |
| `ALGORITHM` | Yes | JWT algorithm, default `HS256` |
| `ACCESS_TOKEN_EXPIRE_MINUTES` | Yes | Access token lifetime |
| `AWS_REGION` | Yes | AWS region, default `ap-southeast-1` |
| `AWS_ACCESS_KEY_ID` | Yes for IAM user auth | IAM access key |
| `AWS_SECRET_ACCESS_KEY` | Yes for IAM user auth | IAM secret key |
| `S3_BUCKET_NAME` | Yes | S3 bucket for uploads |
| `S3_UPLOAD_PREFIX` | No | S3 object prefix, default `uploads` |
| `AI_CORE_URL` | No | Optional AI service URL for chat endpoints |

## 7. Deployment Instructions

The GitHub Actions workflow is located at `.github/workflows/deploy.yml`.

Expected GitHub Actions graph:

```text
Lint -> Test -> Build Docker Image -> Deploy to EC2
```

The workflow runs on pushes to `main` and can also be started manually with `workflow_dispatch`. The deploy job runs only for pushes to `main` after lint, tests, and Docker build validation pass.

### Push Project to GitHub

```bash
git init -b main
git remote add origin https://github.com/huythai1602/fpt-customer-chatbot-api.git
git add .
git commit -m "Initial FastAPI AWS deployment project"
git push -u origin main
```

### GitHub Secrets

Add these repository secrets in GitHub:

| Secret Name | Description |
|---|---|
| `EC2_HOST` | EC2 public IP or DNS name |
| `EC2_SSH_KEY` | Private key for EC2 SSH access |
| `DATABASE_URL` | Full RDS connection string |
| `AWS_ACCESS_KEY_ID` | IAM user access key |
| `AWS_SECRET_ACCESS_KEY` | IAM user secret key |
| `AWS_REGION` | AWS region, for example `ap-southeast-1` |
| `S3_BUCKET_NAME` | S3 bucket name |
| `SECRET_KEY` | Optional JWT signing secret. If omitted, `scripts/deploy.sh` generates or preserves one on EC2. |

Do not paste secrets into the workflow file. The workflow passes them as environment variables to `scripts/deploy.sh`, which writes the EC2 `.env` file without printing secret values.

### Prepare Amazon Linux 2023 EC2

SSH into the EC2 instance and install Git plus Docker:

```bash
sudo dnf update -y
sudo dnf install -y git docker
sudo systemctl enable --now docker
sudo usermod -aG docker ec2-user
newgrp docker
docker --version
docker compose version
```

Make sure the EC2 security group allows inbound:

- SSH `22` from your IP
- TCP `8000` from your IP or required test range

### Deployment Flow

1. Push to the `main` branch.
2. GitHub Actions checks out the code.
3. `Lint` installs dependencies, runs `python -m compileall .`, and runs ruff/flake8 only if configured.
4. `Test` runs `pytest -q` if the `tests/` folder exists.
5. `Build Docker Image` runs `docker build -t fastapi-chatbot-api:test .`.
6. `Deploy to EC2` SSHs as `ec2-user`.
7. `scripts/deploy.sh` clones to `~/fastapi-devops-pipeline` if needed, otherwise resets to `origin/main`.
8. The script writes `.env` from GitHub Secrets.
9. The script runs `docker compose down --remove-orphans` and `docker compose up -d --build`.
10. The script runs `docker ps` and verifies `curl -f http://localhost:8000/health`.

### Verify Deployment

From your browser:

```text
http://<EC2_HOST>:8000/health
http://<EC2_HOST>:8000/docs
```

From EC2:

```bash
cd ~/fastapi-devops-pipeline
docker ps
docker logs -f fastapi-chatbot-api
curl -f http://localhost:8000/health
```

## 8. API Documentation

Interactive documentation:

- Local: `http://localhost:8000/docs`
- EC2: `http://<ec2-public-ip>:8000/docs`

Main endpoints:

| Method | Endpoint | Description |
|---|---|---|
| `GET` | `/` | Health/root response |
| `POST` | `/api/v1/auth/register` | Register user |
| `POST` | `/api/v1/auth/login` | Login and receive JWT |
| `GET` | `/api/v1/users/me` | Current user profile |
| `POST` | `/api/v1/tickets` | Create support ticket |
| `GET` | `/api/v1/tickets` | List support tickets |
| `GET` | `/api/v1/tickets/{ticket_id}` | Get ticket detail |
| `PUT` | `/api/v1/tickets/{ticket_id}` | Update ticket status |
| `DELETE` | `/api/v1/tickets/{ticket_id}` | Cancel ticket |
| `POST` | `/api/v1/bookings` | Create booking |
| `GET` | `/api/v1/bookings` | List bookings |
| `PUT` | `/api/v1/bookings/{booking_id}` | Update booking time |
| `DELETE` | `/api/v1/bookings/{booking_id}` | Cancel booking |
| `POST` | `/files/upload` | Upload file to S3 |
| `POST` | `/api/v1/chat/conversations` | Start AI conversation |
| `POST` | `/api/v1/chat/conversations/{conversation_id}/messages` | Send chat message |

The chat endpoints require the optional AI Core service at `AI_CORE_URL`. The AWS exam deployment can be graded on the FastAPI/RDS/S3/Docker/EC2/GitHub Actions path without exposing the AI Core publicly.

## Submission Screenshot Checklist

- IAM user creation
- Attached IAM policies
- `aws sts get-caller-identity`
- RDS instance details
- Successful database connection or migration output
- S3 bucket configuration
- Successful file upload to S3
- Local Docker build and running container
- EC2 running instance
- EC2 security group inbound rules
- `docker ps` on EC2
- API response from EC2 public IP
- GitHub repository secrets
- Successful GitHub Actions workflow run
- Automated deployment result on EC2
