FROM python:3.11-slim

WORKDIR /app

# Install system dependencies for diagrams (graphviz)
RUN apt-get update && apt-get install -y graphviz && apt-get clean

# Install UV
RUN pip install uv

# Copy pyproject.toml and install dependencies
COPY pyproject.toml .
RUN uv pip install --system -r pyproject.toml

# Copy application code
COPY . .

# Expose port
EXPOSE 8000

# Run the application
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]