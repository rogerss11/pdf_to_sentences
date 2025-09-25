FROM python:3.11-slim

WORKDIR /app

COPY main.py /app/main.py
COPY requirements.txt /app/requirements.txt

RUN pip install --no-cache-dir -r requirements.txt

EXPOSE 8000

ENV MODULE=main
CMD ["sh", "-c", "uvicorn ${MODULE}:app --host 0.0.0.0 --port 8000"]