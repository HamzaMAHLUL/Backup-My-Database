FROM python:3.10-slim 
# Python 3.10 tabanlı bir imaj kullanıyorum

# Gerekli araçları yükle ve saat dilimini Istanbul olarak ayarla
ENV TZ=Europe/Istanbul

RUN apt-get update && \
    apt-get install -y default-mysql-client tzdata && \
    ln -snf /usr/share/zoneinfo/$TZ /etc/localtime && \
    echo $TZ > /etc/timezone && \
    pip install docker schedule mysql-connector-python django python-dotenv pyyaml && \
    apt-get clean

# Çalışma dizini ve dosyaları kopyala
WORKDIR /app
COPY . /app/backup_service

# Yedekleme servisini ve Django arayüzünü başlat
CMD ["sh", "/app/backup_service/start.sh"]
