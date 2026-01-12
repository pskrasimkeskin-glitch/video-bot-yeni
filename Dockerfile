FROM python:3.9-slim

# Video ve resim isleme araclari
RUN apt-get update && apt-get install -y \
    imagemagick \
    libmagick++-dev \
    ghostscript \
    ffmpeg \
    fonts-liberation \
    && rm -rf /var/lib/apt/lists/*

# ImageMagick guvenlik ayarini duzelt (Yazi yazma hatasini onler)
RUN sed -i '/<policy domain="path" rights="none" pattern="@\*"/d' /etc/ImageMagick-6/policy.xml

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

CMD ["gunicorn", "--bind", "0.0.0.0:10000", "--timeout", "300", "app:app"]