const expresss = require('express');

const app = expresss();

app.use(expresss.json());


app.get('/ride1', (req, res) => {
    res.json({ message: 'This is ride 1' });
});



app.listen(3000, () => {
    console.log('Server is running on port 3000');
});