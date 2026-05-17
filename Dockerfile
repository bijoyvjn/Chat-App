# Dockerfile

# Use a minimal Python base image
FROM python:3.10-slim

# Set environment variables
ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

# Set working directory inside the container
WORKDIR /app

# Copy requirements and install dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy project files into container
COPY . .

# Collect static files (optional if using static assets)
RUN python manage.py collectstatic --noinput

# Run the server using gunicorn
# CMD ["daphne", "-b", "0.0.0.0", "-p", "8000", "core.asgi:application"]
# CMD ["gunicorn", "core.wsgi:application", "--bind", "0.0.0.0:8000"]
CMD ["python", "manage.py", "runserver", "0.0.0.0:8000"]
