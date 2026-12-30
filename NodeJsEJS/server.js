const express = require("express");
const path = require("path");
const methodOverride = require("method-override");
// const studentRouter = require("./routes/student");
const exampleRouter = require("./routes/example");

const app = express();

// Views setup
app.set("view engine", "ejs");
app.set("views", path.join(__dirname, "views"));

// Middleware
app.use(express.static(path.join(__dirname, "assets")));
app.use(express.urlencoded({ extended: true }));
app.use(express.json());
app.use(methodOverride("_method"));

// Routes
// app.use("/student", studentRouter);
app.use("/example", exampleRouter);

app.get("/", (req, res) => {
    res.send("Hello");
});

const PORT = process.env.PORT || 3000;
app.listen(PORT, () => {
    console.log(`Server running on port ${PORT}`);
});
