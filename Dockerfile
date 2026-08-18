# 1. Use an official lightweight Python image
FROM python:3.11-slim

# 2. Set environment variables to prevent Python from buffering outputs
ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1

# 3. Set working directory inside the container
WORKDIR /app

# 4. Copy requirements file and install dependencies
COPY requirements.txt /app/
RUN pip install --no-cache-dir -r requirements.txt

# 5. Copy the rest of the project files into the container
COPY . /app/

# 6. Expose port 8000
EXPOSE 8000

# 7. Production entrypoint command using Uvicorn with multiple workers
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000", "--workers", "4"]