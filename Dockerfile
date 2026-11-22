FROM python:3.12-slim

WORKDIR /app


COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .


# --forwarded-allow-ips: trust Render's proxy so request.client is the real visitor IP
# (needed for per-IP rate limiting; otherwise every user shares the proxy's IP).
CMD uvicorn api:app --host 0.0.0.0 --port ${PORT:-8000} --forwarded-allow-ips="*"
