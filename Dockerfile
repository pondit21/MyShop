FROM python:3.13-slim

WORKDIR /app

# সিস্টেম ডিপেন্ডেন্সি (psycopg3-এর জন্য লাইব্রেরি)
RUN apt-get update && apt-get install -y \
    libpq-dev \
    gcc \
    && rm -rf /var/lib/apt/lists/*

# পাইথন ডিপেন্ডেন্সি
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# অ্যাপ্লিকেশন কোড
COPY backend ./backend
COPY .env ./

# পোর্ট এক্সপোজ
EXPOSE 8000

# সার্ভার চালু
CMD ["uvicorn", "backend.app.main:app", "--host", "0.0.0.0", "--port", "8000"]