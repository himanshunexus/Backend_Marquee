import "dotenv/config";
import express from "express";
import compression from "compression";
import bcrypt from "bcrypt";
import crypto from "crypto";
import multer from "multer";
import path from "path";
import { fileURLToPath } from "url";
import { closeDatabase, initializeDatabase, query } from "./db.js";

const __dirname = path.dirname(fileURLToPath(import.meta.url));
const app = express();
const port = process.env.PORT || 8000;
const upload = multer({ storage: multer.memoryStorage(), limits: { fileSize: Number(process.env.MAX_FILE_SIZE || 25) * 1024 * 1024 } });

app.set("view engine", "ejs");
app.set("views", path.join(__dirname, "views"));
app.use(compression());
app.use(express.urlencoded({ extended: true }));
app.use(express.json({ limit: "1mb" }));
app.use(express.static(path.join(__dirname, "public")));

function cookieValue(req, name) {
  const cookie = req.headers.cookie?.split(";").map((item) => item.trim()).find((item) => item.startsWith(`${name}=`));
  return cookie ? decodeURIComponent(cookie.slice(name.length + 1)) : "";
}

function setSessionCookie(res, token) {
  const secure = process.env.NODE_ENV === "production" ? "; Secure" : "";
  res.setHeader("Set-Cookie", `fmsToken=${encodeURIComponent(token)}; Path=/; HttpOnly; SameSite=Lax; Max-Age=604800${secure}`);
}

async function currentUser(req) {
  const token = cookieValue(req, "fmsToken");
  if (!token) return null;
  const result = await query("SELECT u.id, u.name, u.email FROM sessions s JOIN users u ON u.id = s.user_id WHERE s.token = $1", [token]);
  return result.rows[0] || null;
}

async function requireLogin(req, res, next) {
  try {
    req.user = await currentUser(req);
    if (!req.user) return res.redirect("/auth/login");
    next();
  } catch (error) { next(error); }
}

function renderAuth(res, mode, error = "") {
  res.render("auth", { mode, error, title: mode === "login" ? "Sign in" : "Create account" });
}

app.get("/", (req, res) => res.redirect("/file"));
app.get("/health", async (req, res, next) => {
  try { await query("SELECT 1"); res.json({ status: "ok", database: "connected" }); } catch (error) { next(error); }
});

app.get("/auth/login", (req, res) => renderAuth(res, "login"));
app.get("/auth/signup", (req, res) => renderAuth(res, "signup"));
app.post("/auth/signup", async (req, res, next) => {
  try {
    const { name, email, password } = req.body;
    if (!name || !email || !password) return renderAuth(res, "signup", "Name, email and password are required.");
    const passwordHash = await bcrypt.hash(password, 12);
    const user = await query("INSERT INTO users (id, name, email, password_hash) VALUES ($1, $2, LOWER($3), $4) RETURNING id", [crypto.randomUUID(), name.trim(), email.trim(), passwordHash]);
    const token = crypto.randomBytes(32).toString("hex");
    await query("INSERT INTO sessions (token, user_id) VALUES ($1, $2)", [token, user.rows[0].id]);
    setSessionCookie(res, token);
    res.redirect("/file");
  } catch (error) {
    if (error.code === "23505") return renderAuth(res, "signup", "That email is already registered.");
    next(error);
  }
});
app.post("/auth/login", async (req, res, next) => {
  try {
    const result = await query("SELECT * FROM users WHERE email = LOWER($1)", [req.body.email || ""]);
    const user = result.rows[0];
    if (!user || !(await bcrypt.compare(req.body.password || "", user.password_hash))) return renderAuth(res, "login", "Wrong email or password.");
    const token = crypto.randomBytes(32).toString("hex");
    await query("INSERT INTO sessions (token, user_id) VALUES ($1, $2)", [token, user.id]);
    setSessionCookie(res, token);
    res.redirect("/file");
  } catch (error) { next(error); }
});
app.post("/auth/logout", async (req, res, next) => {
  try { await query("DELETE FROM sessions WHERE token = $1", [cookieValue(req, "fmsToken")]); res.setHeader("Set-Cookie", "fmsToken=; Path=/; HttpOnly; SameSite=Lax; Max-Age=0"); res.redirect("/auth/login"); } catch (error) { next(error); }
});

app.get("/file", requireLogin, async (req, res, next) => {
  try {
    const result = await query("SELECT id, original_name AS \"originalName\", display_name AS \"displayName\", mime_type AS \"mimeType\", size, created_at AS \"createdAt\" FROM files WHERE user_id = $1 ORDER BY created_at DESC", [req.user.id]);
    res.render("files", { user: req.user, files: result.rows, message: req.query.message || "" });
  } catch (error) { next(error); }
});

app.post("/file/upload", requireLogin, upload.single("myFile"), async (req, res, next) => {
  try {
    if (!req.file) return res.redirect("/file?message=Please select a file first");
    await query("INSERT INTO files (id, user_id, original_name, display_name, mime_type, size, data) VALUES ($1, $2, $3, $4, $5, $6, $7)", [crypto.randomUUID(), req.user.id, req.file.originalname, req.body.displayName?.trim() || req.file.originalname, req.file.mimetype || "application/octet-stream", req.file.size, req.file.buffer]);
    res.redirect("/file?message=File uploaded");
  } catch (error) { next(error); }
});

app.post("/file/create-txt", requireLogin, async (req, res, next) => {
  try {
    const name = (req.body.name || "untitled.txt").trim().replace(/[^a-zA-Z0-9._-]/g, "_");
    const filename = name.endsWith(".txt") ? name : `${name}.txt`;
    const content = req.body.content || "";
    await query("INSERT INTO files (id, user_id, original_name, display_name, mime_type, size, data) VALUES ($1, $2, $3, $4, 'text/plain', $5, $6)", [crypto.randomUUID(), req.user.id, filename, filename, Buffer.byteLength(content), Buffer.from(content, "utf8")]);
    res.redirect("/file?message=Text file created");
  } catch (error) { next(error); }
});

app.get("/file/download/:id", requireLogin, async (req, res, next) => {
  try {
    const result = await query("SELECT display_name, mime_type, data FROM files WHERE id = $1 AND user_id = $2", [req.params.id, req.user.id]);
    const file = result.rows[0];
    if (!file) return res.status(404).send("File not found");
    res.type(file.mime_type).attachment(file.display_name).send(file.data);
  } catch (error) { next(error); }
});
app.post("/file/rename/:id", requireLogin, async (req, res, next) => {
  try { if (!req.body.displayName?.trim()) return res.redirect("/file?message=Name cannot be empty"); await query("UPDATE files SET display_name = $1 WHERE id = $2 AND user_id = $3", [req.body.displayName.trim(), req.params.id, req.user.id]); res.redirect("/file?message=File renamed"); } catch (error) { next(error); }
});
app.post("/file/delete/:id", requireLogin, async (req, res, next) => {
  try { await query("DELETE FROM files WHERE id = $1 AND user_id = $2", [req.params.id, req.user.id]); res.redirect("/file?message=File deleted"); } catch (error) { next(error); }
});

app.use((error, req, res, next) => {
  console.error(error);
  res.status(error.code === "LIMIT_FILE_SIZE" ? 413 : 500).send(error.code === "LIMIT_FILE_SIZE" ? "File is larger than the upload limit." : "Something went wrong.");
});

initializeDatabase().then(() => app.listen(port, () => console.log(`FMS DB JS running on port ${port}`))).catch((error) => { console.error("Database initialization failed:", error.message); process.exitCode = 1; });
process.on("SIGTERM", async () => { await closeDatabase(); process.exit(0); });