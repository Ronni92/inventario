FROM python:3.10-slim

WORKDIR /app

COPY app.py .
COPY database.py .

RUN pip install flask pika psycopg2-binary

CMD ["python", "app.py"]
