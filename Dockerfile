FROM python:3.12-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY main.py .

ENV APP_VERSION=1.0.0
EXPOSE 8000

CMD ["python", "main.py"]
