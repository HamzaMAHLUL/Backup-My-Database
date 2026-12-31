#!/bin/sh
set -e

# Django veritabanı şemasını hazırla
python venv/UI/manage.py migrate --noinput

# Django arayüzünü 8000 portunda başlat (loglar container çıktısına gider)
python venv/UI/manage.py runserver 0.0.0.0:8000 --noreload &

# Yedekleme zamanlayıcısını ön planda çalıştır
exec python -u backup_service/backup.py
