import express from "express";
import multer from "multer";
import fs from "fs";
import path from "path";
import { fileURLToPath } from "url";
import { requireLogin } from "../controllers/Auth.js";
import { showDashboard, uploadFile, downloadFile, renameFile, deleteFile, helloFile } from "../controllers/file.js";

const fileRouter = express.Router();
const __filename = fileURLToPath(import.meta.url);
const __dirname = path.dirname(__filename);
const uploadsDir = process.env.UPLOAD_DIR || path.join(__dirname, "..", "uploads");

const diskStorage = multer.diskStorage({
  destination: function (req, file, cb) {
    let userUploadDir = path.join(uploadsDir, req.user.id);
    fs.mkdirSync(userUploadDir, { recursive: true });
    cb(null, userUploadDir);
  },
  filename: function (req, file, cb) {
    let safeName = file.originalname.replace(/[^a-zA-Z0-9.-]/g, "_");
    cb(null, Date.now() + "-" + safeName);
  },
});

const upload = multer({
  storage: diskStorage,
  limits: {
    fileSize: 20 * 1024 * 1024,
  },
});

fileRouter.get("/helloFile", helloFile);
fileRouter.get("/", requireLogin, showDashboard);
fileRouter.post("/upload", requireLogin, upload.single("myFile"), uploadFile);
fileRouter.get("/download/:id", requireLogin, downloadFile);
fileRouter.post("/rename/:id", requireLogin, renameFile);
fileRouter.post("/delete/:id", requireLogin, deleteFile);

export default fileRouter;
