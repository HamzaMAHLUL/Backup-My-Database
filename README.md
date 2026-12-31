
# 🐳 Docker-DB-Backup + Django UI

A lightweight, automatic **MySQL database backup system** running inside
Docker --- now with a **Django web interface** to manage and download
backups easily.

This solution scans all Docker containers for specific backup labels and
periodically backs up enabled MySQL databases in `.sql`, `.json`, or
both formats.\
The Django UI allows you to **list containers**, **view backup
history**, **trigger backups manually**, and **download backup files**.

------------------------------------------------------------------------

## 📦 Features

-   🔍 **Auto-discovery** of databases via Docker labels\
-   🕓 **Per-database custom intervals** (e.g. every 30 minutes, hourly,
    daily)\
-   📁 **SQL & JSON** backup formats supported\
-   🐳 **Runs in a Docker container** with minimal dependencies\
-   🔁 **Auto-scheduled** backups using Python's `schedule`\
-   📦 **Backups stored in `./backups/[container_name]/`**\
-   🌐 **Django Web UI**:
    -   Login page (env-based credentials)\
    -   Container list & backup count\
    -   Backup history page per container\
    -   Manual backup trigger & file download

------------------------------------------------------------------------

## 🚀 Project Structure

    docker-db-backup/
    ├── backup-service/           # Backup service container
    │   ├── Dockerfile
    │   ├── main.py
    │   └── requirements.txt
    ├── backups/                  # Generated backups
    ├── mysql-data-*/             # Docker volume mounts
    ├── mysql-init/               # Initialization scripts
    ├── backup.py                 # Main backup script
    ├── docker-compose.yml        # Multi-container Docker setup
    ├── Dockerfile                # Dockerfile for backup service
    ├── UI/                       # Django web interface
    │   ├── login/                # Login app
    │   ├── databaselist/         # Container & backup management app
    │   ├── templates/            # HTML templates
    │   ├── manage.py
    │   └── ...
    └── README.md

------------------------------------------------------------------------

## 🛠️ Requirements

-   Docker Engine\
-   Docker Compose\
-   Python 3.10+ (for Django UI development)

------------------------------------------------------------------------

## 🔧 Setup

### 1. Clone the repository

``` bash
git clone https://github.com/yourusername/docker-db-backup.git
cd docker-db-backup
```

### 2. Build & start the containers

``` bash
docker-compose up -d --build
```

This will:\
- Start 4 MariaDB containers with individual configs\
- Start the `backup-service` container\
- Schedule automatic backups per container based on labels\
- Serve the **Django UI** at <http://localhost:8000>

------------------------------------------------------------------------

## 🌐 Django UI Usage

### 1. Login

-   Navigate to: `http://localhost:8000/login/`\
-   Default credentials are read from environment variables:

``` bash
USER_NAME=root
PASSWORD=Hamza112113172028
```

### 2. Container List

-   After login → `/databaselist/`\
-   Shows all containers from `docker-compose.yml`\
-   Displays **backup count** per container

### 3. Container Detail

-   View existing backups (SQL/JSON)\
-   Download backup files\
-   Trigger **manual backup now** button

If `USER_NAME` / `PASSWORD` environment variables are not set (e.g. on
Vercel), the UI falls back to `root` / `Hamza112113172028`.

### 4. Deploying the UI to Vercel (UI demo only)

Vercel can host **only the Django interface**; it cannot run Docker
containers, MySQL or scheduled backups. The dashboard reads the bundled
`UI/docker-compose.yml` copy to list containers, backup files live under
`backups/` and cannot be created on Vercel.

1.  Import the GitHub repository in Vercel.
2.  Set **Root Directory** to `UI` (Framework Preset is detected as
    **Django** from `UI/requirements.txt`, `UI/manage.py` and
    `UI/vercel.json`).
3.  Deploy. Static assets are collected and served by the Vercel CDN
    automatically.

Optional environment variables (Project Settings → Environment
Variables):

    DJANGO_SECRET_KEY=uzun-rastgele-bir-anahtar
    DJANGO_ALLOWED_HOSTS=.vercel.app,localhost,127.0.0.1
    DJANGO_CSRF_TRUSTED_ORIGINS=https://*.vercel.app
    USER_NAME=root
    PASSWORD=degistir

If labels/containers change in the root `docker-compose.yml`, keep the
copy at `UI/docker-compose.yml` in sync.

------------------------------------------------------------------------

## 🧠 How it Works (Backend)

The `backup.py` script automatically:\
- Connects to Docker Engine via socket\
- Detects containers labeled for backup\
- Schedules backups based on metadata

### Supported Labels

  ------------------------------------------------------------------------------
  Label                              Description
  ---------------------------------- -------------------------------------------
  `mybackup.enable`                  Enable backup (`true` or `false`)

  `mybackup.host`                    Hostname or container name of the DB

  `mybackup.port`                    Port (default: 3306)

  `mybackup.user`                    MySQL username

  `mybackup.password`                MySQL password

  `mybackup.backup_format`           Backup format: `sql`, `json`, or `both`

  `mybackup.backup_interval_hours`   Backup interval in hours (`0.5` = 30 min)

  `mybackup.backup_folder`           Folder name under `./backups/`
  ------------------------------------------------------------------------------

------------------------------------------------------------------------

## 📤 Backup Output

Backups are stored in the following structure:

    ./backups/
    ├── mysql/
    │   └── mysql_2025-08-01_14-00-00.sql
    ├── hamza/
    │   └── hamza_2025-08-01_14-30-00.json
    ...

------------------------------------------------------------------------

## 🧪 Included Services (docker-compose)

-   `mysql`: Main DB (1-hour interval)\
-   `hamza`: Secondary DB (30-min interval)\
-   `hamzam`: Third DB (30-min interval)\
-   `deneme`: Fourth DB (1-hour interval)\
-   `backup-service`: Python-based backup engine\
-   `UI`: Django-based web interface

------------------------------------------------------------------------

## 🔐 Security Notes

-   MySQL credentials are passed via Docker labels (visible in container
    metadata).\
-   Django UI login credentials are read from environment variables.\
-   Do not use this system in production without secrets management and
    secured volumes.

------------------------------------------------------------------------

## 🧼 Recommended `.dockerignore`

``` dockerignore
__pycache__/
*.pyc
backups/
mysql-data-*/
venv/
```

------------------------------------------------------------------------

## 📄 License

This project is shared for learning, internal automation, and
development use only.\
Feel free to extend and customize it to your needs.

------------------------------------------------------------------------

## 🙌 Author

Created by **Hamza Mahlul** --- inspired by automation, Docker, Django,
and clean data practices 🚀
