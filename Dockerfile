FROM python:3.12-slim
WORKDIR /app
COPY deploy/requirements-runtime.txt /tmp/requirements-runtime.txt
RUN pip install --no-cache-dir -r /tmp/requirements-runtime.txt
COPY app ./app
COPY web ./web
COPY reports ./reports
COPY models/model.joblib ./models/model.joblib
EXPOSE 8000
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
