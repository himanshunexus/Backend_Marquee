const express = require("express");
const multer = require("multer");
const { uploadImage } = require("./services/storage.service");

const app = express();

app.use(express.json());

const upload = multer({ storage: multer.memoryStorage() });

app.post("/create-post", upload.single("image"), async (req, res) => {
  try {
    if (!req.file) {
      return res.status(400).json({ message: "No image file provided" });
    }

    const result = await uploadImage(req.file.buffer, req.file.originalname);

    res.status(201).json({
      message: "Post created successfully",
      imageUrl: result.url,
      caption: req.body.caption,
    });
  } catch (error) {
    res.status(500).json({ error: error.message });
  }
});

app.get("/posts", async (req, res) => {
  res.json({ message: "Fetched all posts successfully" });
});

module.exports = app;