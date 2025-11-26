# Auditcity Superset Setup Guide

## Quick Start

### 1. Setup Environment Variables

```bash
# Copy the template to docker/ .env
cp .env.tmpl .env
```

Edit `.env` and set your desired `ADMIN_PASSWORD`:

```
ADMIN_PASSWORD=
```

Add Recaptcha for public registration

```
RECAPTCHA_PUBLIC_KEY=
RECAPTCHA_PRIVATE_KEY=
```

### 2. Build and Start Docker

```bash
# Build the Docker image with your branding
docker compose -f docker-compose-non-dev.yml build --no-cache

# Start all services
docker compose -f docker-compose-non-dev.yml up -d
```

### 3. Access Superset

**URL:** `http://localhost:8088`

**Default Credentials:**

- **Username:** `admin`
- **Password:** Use the `ADMIN_PASSWORD` value from your `.env` file

### 4. Create Additional Admin Account (Optional)

If you need to create another admin user:

```bash
docker exec -it superset_app superset fab create-admin
```

Follow the interactive prompts to enter username, email, password, and name.

## Project Customization

### Branding

- **App Name:** Edit `superset/config.py` line 329 � `APP_NAME = "Auditcity"`
- **Logo:** Place image at `superset-frontend/src/assets/images/auditcity/auditcity-logo.png`
- **Favicon:** Place image at `superset-frontend/src/assets/images/auditcity/favicon.png`
- **Logo Path in Config:** `superset/config.py` line 332 � `APP_ICON = "/static/assets/images/auditcity/auditcity-logo.png"`

After making changes, rebuild:

```bash
docker compose -f docker-compose-non-dev.yml down
docker compose -f docker-compose-non-dev.yml build --no-cache
docker compose -f docker-compose-non-dev.yml up -d
```

## Useful Commands

```bash
# View logs
docker compose -f docker-compose-non-dev.yml logs -f superset

# Stop containers
docker compose -f docker-compose-non-dev.yml down

# Clean up volumes (fresh start)
docker compose -f docker-compose-non-dev.yml down -v

# Access database
docker exec -it superset_db psql -U superset -d superset

# Run superset commands
docker exec -it superset_app superset init
docker exec -it superset_app superset list-users
```

## Environment Variables

Key variables in `.env`:

- `ADMIN_PASSWORD` - Default admin user password
- `DATABASE_PASSWORD` - PostgreSQL password
- `POSTGRES_PASSWORD` - PostgreSQL root password
- `SUPERSET_SECRET_KEY` - Flask secret key (change for production)
- `SUPERSET_LOG_LEVEL` - Logging level (info, debug, warning, error)

## Notes

- Do NOT commit `.env` file to git
- Port 8088 is used by default (configurable via `SUPERSET_PORT` in `.env`)
- Database files are stored in docker volumes
- Frontend and backend are automatically built and included in the Docker image
