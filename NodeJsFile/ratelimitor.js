const express = require('express');
const app = express();



let requestCounts = {};

const rateLimitMiddleware = (req, res, next) => {
    const ip = req.ip;
    const currentTime = Date.now();

    if (!requestCounts[ip]) {
        requestCounts[ip] = [];
    }

    // Remove requests older than 1 minute
    requestCounts[ip] = requestCounts[ip].filter(timestamp => currentTime - timestamp < 60000);

    if (requestCounts[ip].length >= 5) {
        return res.status(429).send("Too many requests. Please try again later.");
    }

    requestCounts[ip].push(currentTime);
    next();
};

app.use(rateLimitMiddleware);

app.get('/ride1', (req, res) => {
    res.json({ message: 'This is ride 1' });
});

app.get('/ride2', (req, res) => {
    res.json({ message: 'This is ride 2' });
});

app.get('/ride3', (req, res) => {
    res.json({ message: 'This is ride 3' });
});

app.get('/ride4', (req, res) => {
    res.json({ message: 'This is ride 4' });
});

app.get('/ride5', (req, res) => {
    res.json({ message: 'This is ride 5' });
});

app.get('/ride6', (req, res) => {
    res.json({ message: 'This is ride 6' });
});

app.listen(3000, () => {
    console.log('Server is running on port 3000');
});