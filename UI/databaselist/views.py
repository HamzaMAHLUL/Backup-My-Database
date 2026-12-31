from django.shortcuts import render, redirect
from django.urls import reverse
from pathlib import Path
import yaml
import os
from django.http import FileResponse, Http404
import mimetypes
from django.contrib import messages
import sys
import datetime

# UI klasörü (manage.py'nin bulunduğu yer) ve proje kökü
UI_ROOT = Path(__file__).resolve().parent.parent
PROJECT_ROOT = UI_ROOT.parent
BASE_DIR = str(PROJECT_ROOT)
if BASE_DIR not in sys.path:
    sys.path.append(BASE_DIR)


def _is_repo_layout():
    """Proje kökünde docker-compose.yml varsa tam repo düzeni kullanılıyor demektir."""
    return (PROJECT_ROOT / 'docker-compose.yml').exists()


def get_compose_path():
    """docker-compose.yml yolunu döndürür (repo kökü veya Vercel için UI klasörü)."""
    if _is_repo_layout():
        return PROJECT_ROOT / 'docker-compose.yml'
    candidate = UI_ROOT / 'docker-compose.yml'
    return candidate if candidate.exists() else None


def get_backups_root():
    """Yedek klasörünün kökünü döndürür."""
    return (PROJECT_ROOT if _is_repo_layout() else UI_ROOT) / 'backups'


def human_size(num_bytes):
    """Bayt cinsinden boyutu okunabilir bir metne çevirir."""
    size = float(num_bytes)
    for unit in ("B", "KB", "MB", "GB", "TB"):
        if size < 1024 or unit == "TB":
            if unit == "B":
                return f"{int(size)} {unit}"
            return f"{size:.1f} {unit}"
        size /= 1024
    return f"{size:.1f} TB"


def get_containers_from_yml():
    yml_path = get_compose_path()
    if yml_path is None:
        return []
    with open(yml_path, 'r', encoding='utf-8') as file:
        data = yaml.safe_load(file)
    containers = []
    for service_name, service_data in data.get('services', {}).items():
        labels = service_data.get('labels', {}) or {}
        # Sadece yedekleme etiketi açık olan veritabanı servislerini göster
        if str(labels.get('mybackup.enable', '')).lower() != 'true':
            continue
        containers.append({
            'name': service_name,
            'container_name': service_data.get('container_name') or service_name,
            'image': service_data.get('image'),
            'labels': labels,
            'volumes': service_data.get('volumes', []) or []
        })
    return containers


def format_interval(interval_hours_str):
    try:
        hours = float(interval_hours_str)
        if hours < 1:
            return f"{int(round(hours * 60))} dk"
        elif hours % 24 == 0:
            return f"{int(hours / 24)} gün"
        elif hours == int(hours):
            return f"{int(hours)} saat"
        else:
            minutes = int(round(hours * 60))
            return f"{minutes} dk"
    except (ValueError, TypeError):
        return str(interval_hours_str)


def build_schedule_text(labels):
    """Etiketlerden okunabilir bir zamanlama özeti üretir."""
    parts = []
    raw_interval = labels.get("mybackup.backup_interval")
    raw_times = labels.get("mybackup.backup_times")

    if raw_interval:
        try:
            minutes = int(round(float(raw_interval) * 60))
            if minutes < 60:
                parts.append(f"Her {minutes} dakikada bir")
            elif minutes % 60 == 0:
                hours = minutes // 60
                if hours % 24 == 0:
                    parts.append(f"Her {hours // 24} günde bir")
                else:
                    parts.append(f"Her {hours} saatte bir")
            else:
                parts.append(f"Her {minutes} dakikada bir")
        except (ValueError, TypeError):
            pass

    if raw_times:
        times = [t.strip() for t in raw_times.split(",") if t.strip()]
        if times:
            parts.append("Her gün " + ", ".join(times))

    return " • ".join(parts) if parts else "Manuel yedekleme"


def get_backup_items(backup_folder):
    """Klasördeki yedek dosyalarını şablon için hazırlar."""
    items = []
    if not (backup_folder.exists() and backup_folder.is_dir()):
        return items

    files = [f for f in backup_folder.iterdir() if f.is_file()]
    files.sort(key=lambda f: f.stat().st_mtime, reverse=True)

    for f in files:
        stat = f.stat()
        ext = f.suffix.lower().lstrip(".").upper() or "FILE"
        items.append({
            "name": f.name,
            "format": ext,
            "format_key": ext.lower(),
            "size": human_size(stat.st_size),
            "size_bytes": stat.st_size,
            "modified": datetime.datetime.fromtimestamp(stat.st_mtime).strftime("%d.%m.%Y %H:%M"),
            "mtime": stat.st_mtime,
        })
    return items


def index(request):
    containers = get_containers_from_yml()
    backups_root = get_backups_root()
    total_backups = 0
    total_bytes = 0
    scheduled_count = 0

    for container in containers:
        container["detail_url"] = reverse("container_detail", args=[container["container_name"]])

        labels = container["labels"]
        backup_folder_name = labels.get("mybackup.backup_folder", container["container_name"])
        backup_folder = backups_root / backup_folder_name

        items = get_backup_items(backup_folder)
        container["backup_count"] = len(items)
        folder_bytes = sum(i["size_bytes"] for i in items)
        container["backup_size"] = human_size(folder_bytes)
        container["folder"] = backup_folder_name
        container["format"] = labels.get("mybackup.backup_format", "sql").upper()
        container["schedule"] = build_schedule_text(labels)
        container["host"] = labels.get("mybackup.host", container["container_name"])

        if labels.get("mybackup.backup_interval") or labels.get("mybackup.backup_times"):
            scheduled_count += 1

        total_backups += len(items)
        total_bytes += folder_bytes

        # Volumes update (UI'da klasör adıyla göster)
        new_volumes = []
        for vol in container.get("volumes", []):
            parts = vol.split(":")
            if len(parts) == 2:
                parts[0] = backup_folder_name
                new_volumes.append(":".join(parts))
            else:
                new_volumes.append(vol)
        container["volumes"] = new_volumes

    context = {
        "containers": containers,
        "total_backups": total_backups,
        "total_size": human_size(total_bytes),
        "scheduled_count": scheduled_count,
    }
    return render(request, 'databaselist/index.html', context)


def container_detail(request, container_name):
    containers = get_containers_from_yml()
    container = next((c for c in containers if c['container_name'] == container_name), None)
    if not container:
        return render(request, '404.html', status=404)

    labels = container["labels"]
    backup_folder_name = labels.get("mybackup.backup_folder", container["container_name"])
    backup_folder = get_backups_root() / backup_folder_name

    backups = get_backup_items(backup_folder)
    container["backups"] = backups
    container["backup_count"] = len(backups)
    container["backup_size"] = human_size(sum(b["size_bytes"] for b in backups))
    container["folder"] = backup_folder_name
    container["format"] = labels.get("mybackup.backup_format", "sql").upper()
    container["schedule_text"] = build_schedule_text(labels)

    # Gizli bilgileri (şifre) ve ayrıca gösterilen zamanlama etiketlerini ayıkla
    hidden_keys = {"mybackup.password", "mybackup.backup_interval", "mybackup.backup_times"}
    labels_display = []
    for key, value in labels.items():
        if key in hidden_keys or "password" in key.lower() or "secret" in key.lower():
            continue
        labels_display.append({"key": key, "value": value})
    container["labels_display"] = labels_display

    raw_interval = labels.get("mybackup.backup_interval")
    backup_interval = format_interval(raw_interval) if raw_interval else None

    raw_times = labels.get("mybackup.backup_times")
    backup_times = [t.strip() for t in raw_times.split(",") if t.strip()] if raw_times else []

    return render(request, 'databaselist/detail.html', {
        'container': container,
        'backup_interval': backup_interval,
        'backup_times': backup_times
    })


def download_backup(request, container_name, filename):
    containers = get_containers_from_yml()
    container = next((c for c in containers if c['container_name'] == container_name), None)
    if not container:
        raise Http404("Container bulunamadı")

    backup_folder_name = container["labels"].get("mybackup.backup_folder", container["container_name"])
    file_path = get_backups_root() / backup_folder_name / filename

    if not file_path.exists():
        raise Http404("Dosya bulunamadı")

    mime_type, _ = mimetypes.guess_type(str(file_path))
    return FileResponse(open(file_path, 'rb'), content_type=mime_type, as_attachment=True, filename=filename)


def backup_now(request, container_name):
    containers = get_containers_from_yml()
    container = next((c for c in containers if c['container_name'] == container_name), None)
    if not container:
        messages.error(request, "Container bulunamadı.")
        return redirect('container_list')

    # Yedekleme servisi yalnızca Docker ortamında (repo köküyle birlikte) kullanılabilir.
    try:
        from backup_service import backup
    except Exception:
        messages.error(
            request,
            "Yedekleme servisi bu ortamda kullanılamıyor. Yedek almak için projeyi Docker Compose ile çalıştırın.",
        )
        return redirect('container_detail', container_name=container_name)

    labels = container.get("labels", {})
    db_item = backup.DbItem(
        container_name=container_name,
        host=labels.get("mybackup.host", "localhost"),
        port=int(labels.get("mybackup.port", 3306)),
        user=labels.get("mybackup.user", "root"),
        password=labels.get("mybackup.password", ""),
        backup_format=labels.get("mybackup.backup_format", "both").lower(),
        backup_enabled=True,
        backup_folder=labels.get("mybackup.backup_folder", container_name),
    )

    # Yedekleme servisindeki ortak fonksiyonu kullan (SQL/JSON)
    try:
        downloaded_file = backup.backup_mysql_database(db_item)
    except Exception:
        messages.error(request, "Yedekleme başarısız oldu.")
        return redirect('container_detail', container_name=container_name)

    if downloaded_file and os.path.exists(downloaded_file):
        file_path = Path(downloaded_file)
        mime_type, _ = mimetypes.guess_type(str(file_path))
        return FileResponse(open(file_path, 'rb'),
                            content_type=mime_type, as_attachment=True,
                            filename=file_path.name)
    else:
        messages.error(request, "Yedekleme başarısız oldu.")
        return redirect('container_detail', container_name=container_name)
