# FMS DB JS

PostgreSQL-backed file management system using Node.js, Express, EJS, HTML, CSS and vanilla JavaScript.

## Features

- Signup, login, logout and database-backed sessions
- Upload any file type, including images, PDF, TXT and JSON
- Create a `.txt` file directly in the browser
- Per-user file list, rename, download and delete
- File metadata and file bytes stored in PostgreSQL
- 25 MB upload limit by default, configurable with `MAX_FILE_SIZE`
- `/health` endpoint for Render or AWS health checks

## Run locally

Create a PostgreSQL database named `fms`, then run:

```bash
cp .env.example .env
npm install
npm start
```

Set `DATABASE_URL` in `.env` if your local PostgreSQL credentials differ. Tables are created automatically on startup.

## Render or AWS

Use a managed PostgreSQL database and set these environment variables:

```text
DATABASE_URL=<managed-postgres-connection-string>
DATABASE_SSL=true
NODE_ENV=production
```

Build command: `npm install`  
Start command: `npm start`  
Health check path: `/health`

The app stores file bytes in PostgreSQL, so it does not depend on the temporary local filesystem used by many hosted services. For very large files, move binary storage to S3-compatible object storage and keep metadata in PostgreSQL.