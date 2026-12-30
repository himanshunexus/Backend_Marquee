const express = require('express');
const app = express();

app.get('/ride1', (req, res) => {
    res.status(200).json({ message: 'This is ride 1' });

});
app.use((err, req, res, next) => {
    console.error(err.stack);
    res.status(500).send('Something went wrong! Please try again later.');
});
app.listen(3000, () => {
    console.log('Server is running on port 3000');
});