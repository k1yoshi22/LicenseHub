FROM python:3.13-slim
WORKDIR /app
COPY backend/ /app/
COPY frontend/ /frontend/
RUN pip install --no-cache-dir -r requirements.txt
ENV LICENSEHUB_DATA_DIR=/tmp/licensehub-ci
EXPOSE 5000
CMD ["python", "-m", "flask", "--app", "app", "run", "--host=0.0.0.0"]
