FROM python:3.11-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY config/ ./config/
COPY data/ ./data/
COPY src/ ./src/

ENV PYTHONPATH=/app/src

CMD ["python", "-m", "bedrock_eval.cli", "run"]
