FROM python:3.12-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY app.py storage.py index.html ./
COPY static ./static
ENV PYTHONDONTWRITEBYTECODE=1
USER 10001
CMD ["python","-c","from app import create_app; create_app('/tmp/rooms.db').run(host='0.0.0.0')"]
