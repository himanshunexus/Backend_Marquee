const mahi = require('express');
const app = mahi();

app.use(mahi.json());

const users = [{
    name: 'John',
    kidney: [{
        healthy: false
    }]
}];

app.get('/', (req, res) => {
    const johnKidney = users[0].kidney[0];
    if (johnKidney.healthy) {
        return res.send('John\'s kidney is healthy.');
    } else {
        return res.send('John\'s kidney is not healthy.');
    }
});

app.post("/kidney", (req, res) => {
    if (!req.body || req.body.healthy === undefined) {
        return res.status(400).send("Invalid JSON payload.");
    }

    const isHealthy = req.body.healthy;
    users[0].kidney.push({
        healthy: isHealthy
    });
    
    return res.send('John\'s kidney has been added.');
});

app.put("/update-kidney", (req, res) => {
    if (!req.body || req.body.healthy === undefined) {
        return res.status(400).send("Invalid JSON payload.");
    }

    const newkidney = req.body.healthy;
    if(users[0].kidney.length > 0) {
        users[0].kidney[0].healthy = newkidney;
        return res.send('John\'s kidney has been updated.');
    } else {
        return res.status(404).send("No kidney found to update.");
    }   
});

app.delete("/delete-kidney", (req, res) => {
    if(users[0].kidney.length > 0) {
        users[0].kidney.pop();
        return res.send('John\'s kidney has been deleted.');
    } else {
        return res.status(404).send("No kidney found to delete.");
    }
});

app.listen(3000, () => {
    console.log("Server is running on port 3000");
});
