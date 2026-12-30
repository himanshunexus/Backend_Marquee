# File Management System

Simple Node, Express and EJS file manager.

## Features

- Signup and login
- Profile picture upload
- File upload
- File list for each user
- Download files
- Rename file display name
- Delete files
- Simple JSON storage, no database setup

## Run Locally

```bash
npm install
npm run dev
```

Open:

```text
http://localhost:8000
```

## Deploy Suggestion

Use Render for this project. Vercel is not a good fit for local file uploads because serverless file storage is temporary.

Render settings:

```text
Build Command: npm install
Start Command: npm start
```

Environment variables:

```text
PORT=10000
NODE_ENV=production
DATA_DIR=/var/data/fms/data
UPLOAD_DIR=/var/data/fms/uploads
```

Add a Render persistent disk and mount it at:

```text
/var/data
```

Without a persistent disk, the app will still run, but uploaded files and JSON data can disappear after redeploys or restarts.
