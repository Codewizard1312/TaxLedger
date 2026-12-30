FROM python:3.12-slim
WORKDIR /app
COPY apps/api/requirements.txt ./requirements.txt
RUN pip install --no-cache-dir -r requirements.txt
COPY packages ./packages
COPY data/official-rules ./data/official-rules
COPY data/synthetic ./data/synthetic
COPY apps/api ./apps/api
ENV PYTHONPATH=/app/apps/api:/app/packages/tax-rules:/app/packages/tax-engine:/app/packages/itr-schema:/app/packages/document-parser:/app/packages/validation:/app/packages/analytics
EXPOSE 8000
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]