const mongoose = require("mongoose");

async function connectDB() {
  const mongoUri = process.env.MONGO_URI;

  if (!mongoUri || mongoUri.includes("<") || mongoUri.includes("YOUR_")) {
    console.warn("MongoDB URI is not configured. Running without database for now.");
    return;
  }

  try {
    await mongoose.connect(mongoUri);
    console.log("Connected to DB successfully!");
  } catch (error) {
    console.error("Database connection error:", error.message);
  }
}

module.exports = connectDB;