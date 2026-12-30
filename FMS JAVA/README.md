# FMS JAVA

Plain Java file management system. No Spring Boot and no external backend library.

## Features

- Upload images, PDFs, text files and other files
- Create folders
- Open folders and subfolders
- Create `.txt` files from the browser
- Download files
- Delete files and folders
- Simple white UI
- Runs with Java only

## Run Locally

Requires Java 25 LTS or newer.

Compile:

```bash
javac -d out src/Main.java
```

Run:

```bash
java -cp out Main
```

Open:

```text
http://localhost:8080
```

## Change Port

macOS/Linux:

```bash
PORT=9000 java -cp out Main
```

Windows PowerShell:

```powershell
$env:PORT=9000
java -cp out Main
```

## Docker Run

```bash
docker build -t fms-java .
docker run -p 8080:8080 -v fms-java-data:/app/storage fms-java
```

## Cloud Deploy

Use any cloud platform that supports Docker, for example Render, Railway or Fly.io.

For Render:

```text
Environment: Docker
Port: 8080
```

Add a persistent disk if you want uploaded files to remain after redeploys.

Useful environment variable:

```text
STORAGE_DIR=/app/storage
```
