# Deployment Instructions

This project is set up for production-ready deployment using Docker and Docker Compose.

## Prerequisites

- Docker installed
- Docker Compose installed

## Quick Start (Development/Local Testing)

1. **Clone the repository.**
2. **Set up Environment Variables:**
   - Copy `backend/.env.example` to `backend/.env` and update values.
   - Copy `frontend/.env.example` to `frontend/.env` and update values.
3. **Build and Start:**
   ```bash
   docker compose up --build
   ```
4. **Access the Application:**
   - Frontend: [http://localhost:8080](http://localhost:8080)
   - Backend API Docs: [http://localhost:8000/docs](http://localhost:8000/docs)

## Production Deployment Checklist

### 1. Security

- [ ] Change `SECRET_KEY` in `backend/.env`.
- [ ] Use strong passwords for PostgreSQL (`POSTGRES_PASSWORD`).
- [ ] Ensure `DEBUG=false` in production.
- [ ] Update `CORS_ORIGINS` to match your production domain.

### 2. Infrastructure

- [ ] If using AWS S3 for storage, ensure AWS credentials and bucket names are set in `backend/.env`.
- [ ] For persistent storage, the `postgres_data` volume ensures your database persists.
- [ ] The `backend/uploads` directory is mounted as a volume to persist local file uploads.

### 3. Monitoring & Logs

- Logs can be viewed with `docker compose logs -f`.
- The application uses a custom logger defined in `app.core.logging`.

## Database Migrations

The application currently uses `Base.metadata.create_all` in `app.core.database.init_db` (triggered by FastAPI `lifespan`). For production, it is recommended to use **Alembic** for more robust version control of your schema.
