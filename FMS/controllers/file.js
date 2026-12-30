import fs from "fs";
import path from "path";
import { fileURLToPath } from "url";

const __filename = fileURLToPath(import.meta.url);
const __dirname = path.dirname(__filename);
const rootDir = path.join(__dirname, "..");
const dataDir = process.env.DATA_DIR || path.join(rootDir, "data");
const uploadsDir = process.env.UPLOAD_DIR || path.join(rootDir, "uploads");
const filesData = path.join(dataDir, "files.json");

function makeSureFileExists(filePath, emptyValue) {
  fs.mkdirSync(dataDir, { recursive: true });

  if (!fs.existsSync(filePath)) {
    fs.writeFileSync(filePath, JSON.stringify(emptyValue, null, 2));
  }
}

function readFiles() {
  makeSureFileExists(filesData, []);
  let text = fs.readFileSync(filesData, "utf-8");

  if (text.trim() === "") {
    return [];
  }

  return JSON.parse(text);
}

function writeFiles(files) {
  fs.writeFileSync(filesData, JSON.stringify(files, null, 2));
}

function niceSize(size) {
  let kb = size / 1024;
  let mb = kb / 1024;

  if (mb >= 1) {
    return mb.toFixed(2) + " MB";
  }

  return kb.toFixed(1) + " KB";
}

function getUserFile(req, fileId) {
  let allFiles = readFiles();
  let file = allFiles.find((item) => item.id === fileId && item.userId === req.user.id);

  return {
    allFiles,
    file,
  };
}

export function showDashboard(req, res) {
  let allFiles = readFiles();
  let userFiles = allFiles
    .filter((file) => file.userId === req.user.id)
    .sort((a, b) => new Date(b.uploadedAt) - new Date(a.uploadedAt));

  res.render("files", {
    title: "My Files",
    user: req.user,
    files: userFiles,
    error: "",
    message: req.query.message || "",
  });
}

export function uploadFile(req, res) {
  try {
    if (!req.file) {
      return res.redirect("/file?message=Please select a file first");
    }

    let allFiles = readFiles();
    let newFile = {
      id: Date.now().toString(),
      userId: req.user.id,
      originalName: req.file.originalname,
      displayName: req.body.displayName || req.file.originalname,
      savedName: req.file.filename,
      size: req.file.size,
      sizeText: niceSize(req.file.size),
      mimetype: req.file.mimetype,
      uploadedAt: new Date().toISOString(),
    };

    allFiles.push(newFile);
    writeFiles(allFiles);

    res.redirect("/file?message=File uploaded");
  } catch (err) {
    console.log(err);
    res.status(500).send("Upload failed");
  }
}

export function downloadFile(req, res) {
  let result = getUserFile(req, req.params.id);

  if (!result.file) {
    return res.status(404).send("File not found");
  }

  let filePath = path.join(uploadsDir, req.user.id, result.file.savedName);

  if (!fs.existsSync(filePath)) {
    return res.status(404).send("File missing from server");
  }

  res.download(filePath, result.file.displayName);
}

export function renameFile(req, res) {
  let result = getUserFile(req, req.params.id);

  if (!result.file) {
    return res.status(404).send("File not found");
  }

  if (!req.body.displayName) {
    return res.redirect("/file?message=Name cannot be empty");
  }

  result.file.displayName = req.body.displayName;
  writeFiles(result.allFiles);

  res.redirect("/file?message=File renamed");
}

export function deleteFile(req, res) {
  let result = getUserFile(req, req.params.id);

  if (!result.file) {
    return res.status(404).send("File not found");
  }

  let filePath = path.join(uploadsDir, req.user.id, result.file.savedName);

  if (fs.existsSync(filePath)) {
    fs.unlinkSync(filePath);
  }

  let keptFiles = result.allFiles.filter((item) => item.id !== result.file.id);
  writeFiles(keptFiles);

  res.redirect("/file?message=File deleted");
}

export function helloFile(req, res) {
  res.send({ status: 200, message: "Hello from file route" });
}
