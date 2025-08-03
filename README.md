# Diagram API Service

Stateless, async Python API service using FastAPI. Generates diagrams from natural language descriptions via the diagrams library and Google Gemini LLM. Supports compute, database, queue, load balancer, monitoring, and cluster nodes. Includes an assistant endpoint for interactive responses.

# Requirements

- Python 3.11+
- UV for package management
- Google Gemini API key
- Docker (optional)

# Local Setup

Step 1: Create project directory
Place all project files in a folder
Create subfolders: mkdir tmp logs

Step 2: Verify Python
Check: python3 --version
Install Python 3.11+ if needed: https://www.python.org/downloads/ (Windows) or sudo apt-get install python3.11 (Linux)

Step 3: Create virtual environment
Run: python -m venv venv
Activate: source venv/bin/activate (Windows: venv\Scripts\activate)

Step 4: Install UV
Run: pip install uv

Step 5: Install dependencies
Run: uv pip install -r pyproject.toml
Or generate pyproject.toml: uv pip install fastapi google-generativeai diagrams pydantic loguru python-dotenv uvicorn pytest pytest-asyncio; uv pip freeze > requirements.txt

Step 6: Configure environment variables
Copy: cp .env.example .env
Edit .env:
GEMINI_API_KEY=your-api-key-here
TEMP_DIR=tmp

Step 7: Run application
Run: uvicorn main:app --host 0.0.0.0 --port 8000

Step 8: Access API
Open http://localhost:8000/docs in browser
Use curl or Postman

# Docker Setup

Step 1: Install Docker
Windows/Mac: Get Docker Desktop from https://www.docker.com/products/docker-desktop/
Linux: Run:
sudo apt-get update
sudo apt-get install -y docker.io
sudo systemctl start docker
sudo systemctl enable docker
Verify: docker --version

Step 2: Install Docker Compose (if not included)
Linux: Run:
sudo curl -L "https://github.com/docker/compose/releases/download/v2.24.5/docker-compose-$(uname -s)-$(uname -m)" -o /usr/local/bin/docker-compose
sudo chmod +x /usr/local/bin/docker-compose
Verify: docker-compose --version

Step 3: Configure environment variables
Copy: cp .env.example .env
Edit .env:
GEMINI_API_KEY=your-api-key-here
TEMP_DIR=/tmp/diagrams

Step 4: Create directories
Run: mkdir tmp logs

Step 5: Build and run container
Run: docker-compose up --build

Step 6: Access API
Open http://localhost:8000/docs
Use curl or Postman

Step 7: Stop container
Run: docker-compose down

# Example Usage

## Generate Diagram Endpoint
Endpoint: POST /generate-diagram
Request:
{
  "description": "Create a diagram with an Application Load Balancer, two EC2 instances in a Web Tier cluster, and an RDS database."
}
Response: PNG image (diagram.png)
Curl: curl -X POST "http://localhost:8000/generate-diagram" -H "Content-Type: application/json" -d '{"description": "Create a diagram with an Application Load Balancer, two EC2 instances in a Web Tier cluster, and an RDS database."}' --output diagram.png

## Assistant Endpoint
Endpoint: POST /assistant
Request:
{
  "query": "Create a diagram for a microservices architecture with an API Gateway, three services in a cluster, an SQS queue, and CloudWatch."
}
Response:
{
  "type": "diagram_spec",
  "content": {
    "name": "Microservices",
    "nodes": [...],
    "connections": [...],
    "image_path": "/tmp/diagrams/microservices_abc123.png"
  }
}
Curl: curl -X POST "http://localhost:8000/assistant" -H "Content-Type: application/json" -d '{"query": "Create a diagram for a microservices architecture with an API Gateway, three services in a cluster, an SQS queue, and CloudWatch."}'

# Considerations and Limitations

- Input validation: Supports alphanumeric, basic punctuation, Cyrillic
- Temporary files: Saved in TEMP_DIR (default: /tmp/diagrams), deleted after 2 seconds
- LLM dependency: Needs Google Gemini API key and internet
- Cluster connections: Only clusters connect to shared resources
- Testing: Unit tests cover core functionality; more edge-case tests needed

# Running Tests

Step 1: Install test dependencies
Run: uv pip install pytest pytest-asyncio

Step 2: Run tests
Run: pytest