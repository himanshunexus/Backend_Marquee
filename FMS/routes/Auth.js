import express from "express";
import multer from "multer";
import fs from "fs";
import path from "path";
import { fileURLToPath } from "url";
import { showSignup, showLogin, signup, login, logout } from "../controllers/Auth.js";

const authRouter = express.Router();
const __filename = fileURLToPath(import.meta.url);
const __dirname = path.dirname(__filename);
const uploadsDir = process.env.UPLOAD_DIR || path.join(__dirname, "..", "uploads");
const profileDir = path.join(uploadsDir, "profilePictures");

fs.mkdirSync(profileDir, { recursive: true });

const diskStorage = multer.diskStorage({
  destination: function (req, file, cb) {
    cb(null, profileDir);
  },
  filename: function (req, file, cb) {
    let safeName = file.originalname.replace(/[^a-zA-Z0-9.-]/g, "_");
    cb(null, Date.now() + "-" + safeName);
  },
});

const upload = multer({ storage: diskStorage });

authRouter.get("/signup", showSignup);
authRouter.get("/login", showLogin);
authRouter.post("/signup", upload.single("dp"), signup);
authRouter.post("/login", login);
authRouter.post("/logout", logout);

export default authRouter;
