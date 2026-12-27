
# 1. Use an official lightweight Python image
FROM python:3.12-slim

# 2. Set the working directory
WORKDIR /app

# 3. Copy dependency list
COPY requirements.txt .

# 4. Install Python dependencies
RUN pip install --no-cache-dir -r requirements.txt

# 5. Copy application code
COPY app/ ./app/

# 6. Create log directory and non-root user
RUN mkdir -p /app/logs \
    && useradd --create-home appuser \
    && chown -R appuser:appuser /app

# 7. Switch to the non-root user
USER appuser

# 8. Make port 8000 available
EXPOSE 8000

# 9. Start FastAPI application
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
