FROM python:3.10-alpine

WORKDIR /app

COPY main.py requirements.txt .

RUN pip install -r requirements.txt

CMD ["python", "-u", "main.py"]
