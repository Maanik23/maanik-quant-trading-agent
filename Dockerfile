FROM python:3.12-slim

WORKDIR /app

# Install dependencies (versions pinned in requirements.txt)
COPY requirements.txt ./
RUN pip install --no-cache-dir -r requirements.txt

# Copy source
COPY src ./src

# API defaults
ENV APP_PORT=3000
EXPOSE 3000

ENTRYPOINT ["python", "-m", "src.main"]
