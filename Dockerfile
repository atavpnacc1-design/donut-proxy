FROM python:3.11-slim
WORKDIR /app
COPY proxy.py .
CMD ["python3", "-u", "proxy.py"]
