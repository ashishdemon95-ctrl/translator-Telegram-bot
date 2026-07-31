FROM python:3.11-slim

# Prevent Python from writing .pyc files and buffering stdout (better for logs on Railway)
ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

WORKDIR /app

# Install dependencies first (better Docker layer caching)
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy the rest of the bot
COPY . .

# The bot uses long-polling, not a webhook, so no port needs to be exposed.
CMD ["python", "bot.py"]
