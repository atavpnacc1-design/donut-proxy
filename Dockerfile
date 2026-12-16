FROM python:3.11-slim
WORKDIR /app
COPY proxy.py .
EXPOSE 19133/udp
CMD ["python3", "-u", "proxy.py"]
