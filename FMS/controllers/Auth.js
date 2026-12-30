import bcrypt from "bcrypt";
import crypto from "crypto";
import fs from "fs";
import path from "path";
import { fileURLToPath } from "url";

const __filename = fileURLToPath(import.meta.url);
const __dirname = path.dirname(__filename);
const rootDir = path.join(__dirname, "..");
const dataDir = process.env.DATA_DIR || path.join(rootDir, "data");
const usersFile = path.join(dataDir, "users.json");
const sessionsFile = path.join(dataDir, "sessions.json");

function makeSureFileExists(filePath, emptyValue) {
  fs.mkdirSync(dataDir, { recursive: true });

  if (!fs.existsSync(filePath)) {
    fs.writeFileSync(filePath, JSON.stringify(emptyValue, null, 2));
  }
}

function readJson(filePath, emptyValue) {
  makeSureFileExists(filePath, emptyValue);
  let text = fs.readFileSync(filePath, "utf-8");

  if (text.trim() === "") {
    return emptyValue;
  }

  return JSON.parse(text);
}

function writeJson(filePath, data) {
  fs.writeFileSync(filePath, JSON.stringify(data, null, 2));
}

function getCookie(req, name) {
  let cookieHeader = req.headers.cookie || "";
  let parts = cookieHeader.split("; ");

  for (let part of parts) {
    let pair = part.split("=");

    if (pair[0] === name) {
      return pair[1];
    }
  }

  return "";
}

function makeCookie(name, value) {
  let cookie = `${name}=${value}; Path=/; HttpOnly; SameSite=Lax; Max-Age=604800`;

  if (process.env.NODE_ENV === "production") {
    cookie += "; Secure";
  }

  return cookie;
}

export function showSignup(req, res) {
  res.render("Auth", {
    mode: "signup",
    title: "Create Account",
    error: "",
    user: null,
  });
}

export function showLogin(req, res) {
  res.render("Auth", {
    mode: "login",
    title: "Login",
    error: "",
    user: null,
  });
}

export async function signup(req, res) {
  try {
    let body = req.body;
    let file = req.file;

    if (!body.name || !body.email || !body.password) {
      return res.status(400).render("Auth", {
        mode: "signup",
        title: "Create Account",
        error: "Please fill name, email and password.",
        user: null,
      });
    }

    let users = readJson(usersFile, []);
    let alreadyUser = users.find((user) => user.email === body.email);

    if (alreadyUser) {
      return res.status(400).render("Auth", {
        mode: "signup",
        title: "Create Account",
        error: "Email already registered. Please login.",
        user: null,
      });
    }

    let salt = await bcrypt.genSalt(10);
    let hashedPassword = await bcrypt.hash(body.password, salt);
    let newUser = {
      id: crypto.randomUUID(),
      name: body.name,
      email: body.email,
      password: hashedPassword,
      dp: file ? `/uploads/profilePictures/${file.filename}` : "",
      createdAt: new Date().toISOString(),
    };

    users.push(newUser);
    writeJson(usersFile, users);

    let sessions = readJson(sessionsFile, []);
    let token = crypto.randomBytes(32).toString("hex");
    sessions.push({
      token,
      userId: newUser.id,
      createdAt: new Date().toISOString(),
    });
    writeJson(sessionsFile, sessions);

    res.setHeader("Set-Cookie", makeCookie("fmsToken", token));
    res.redirect("/file");
  } catch (err) {
    console.log(err);
    res.status(500).send("Signup failed");
  }
}

export async function login(req, res) {
  try {
    let body = req.body;

    if (!body.email || !body.password) {
      return res.status(400).render("Auth", {
        mode: "login",
        title: "Login",
        error: "Please enter email and password.",
        user: null,
      });
    }

    let users = readJson(usersFile, []);
    let user = users.find((singleUser) => singleUser.email === body.email);

    if (!user) {
      return res.status(400).render("Auth", {
        mode: "login",
        title: "Login",
        error: "Wrong email or password.",
        user: null,
      });
    }

    let passwordOk = await bcrypt.compare(body.password, user.password);

    if (!passwordOk) {
      return res.status(400).render("Auth", {
        mode: "login",
        title: "Login",
        error: "Wrong email or password.",
        user: null,
      });
    }

    let sessions = readJson(sessionsFile, []);
    let token = crypto.randomBytes(32).toString("hex");
    sessions.push({
      token,
      userId: user.id,
      createdAt: new Date().toISOString(),
    });
    writeJson(sessionsFile, sessions);

    res.setHeader("Set-Cookie", makeCookie("fmsToken", token));
    res.redirect("/file");
  } catch (err) {
    console.log(err);
    res.status(500).send("Login failed");
  }
}

export function logout(req, res) {
  let token = getCookie(req, "fmsToken");
  let sessions = readJson(sessionsFile, []);
  let keptSessions = sessions.filter((session) => session.token !== token);

  writeJson(sessionsFile, keptSessions);
  res.setHeader("Set-Cookie", "fmsToken=; Path=/; HttpOnly; Max-Age=0");
  res.redirect("/auth/login");
}

export function getLoggedInUser(req) {
  let token = getCookie(req, "fmsToken");

  if (!token) {
    return null;
  }

  let sessions = readJson(sessionsFile, []);
  let session = sessions.find((item) => item.token === token);

  if (!session) {
    return null;
  }

  let users = readJson(usersFile, []);
  let user = users.find((singleUser) => singleUser.id === session.userId);

  if (!user) {
    return null;
  }

  return {
    id: user.id,
    name: user.name,
    email: user.email,
    dp: user.dp,
  };
}

export function requireLogin(req, res, next) {
  let user = getLoggedInUser(req);

  if (!user) {
    return res.redirect("/auth/login");
  }

  req.user = user;
  next();
}
