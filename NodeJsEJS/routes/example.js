const express = require("express");
const multer = require("multer"); 
const exampleRouter = express.Router();

// 2. Configure upload storage/destination
const upload = multer({ dest: "assets/uploads/" }); 

let food = ["Apple", "Mango", "Pineapple", "Kiwi"];

exampleRouter.get("/food", (req, res) => {
    try {
        res.render("food", {
            food: food
        });
    } catch (error) {
        console.log(error);
        res.send("Yo error!");
    }
});

exampleRouter.post("/add", upload.single("image"), (req, res) => {
    try {
        console.log(req.file);
        console.log(req.body);
        food.push(req.body.name);
        res.redirect("/example/food");
    } catch (error) {
        console.log(error);
        res.send("Yo error");
    }
});

module.exports = exampleRouter;