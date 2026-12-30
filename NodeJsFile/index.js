const express = require('express');
const app = express();

app.use(express.json());

const filesArray = [{
    id: 1,
    name: 'file1.txt',
    content: 'This is the content of file 1.'
}, {
    id: 2,
    name: 'file2.txt',
    content: 'This is the content of file 2.'
}]

app.get('/', (req, res) => {
    res.json(filesArray);
});

app.put('/update-file/:id', (req, res) => {
    const fileId = parseInt(req.params.id);
    const updatedContent = req.body.content;

    if (!updatedContent) {
        return res.status(400).send("Invalid JSON payload.");
    }

    const file = filesArray.find(f => f.id === fileId);
    if (file) {
        file.content = updatedContent;
        return res.send(`File with id ${fileId} has been updated.`);
    } else {
        return res.status(404).send("File not found.");
    }
});

app.delete('/delete-file/:id', (req, res) => {
    const fileId = parseInt(req.params.id);
    const fileIndex = filesArray.findIndex(f => f.id === fileId);

    if (fileIndex !== -1) {
        filesArray.splice(fileIndex, 1);
        return res.send(`File with id ${fileId} has been deleted.`);
    } else {
        return res.status(404).send("File not found.");
    }
});

app.post('/add-file', (req, res) => {
    const newFile = req.body;

    if (!newFile || !newFile.name || !newFile.content) {
        return res.status(400).send("Invalid JSON payload.");
    }

    const newId = filesArray.length > 0 ? filesArray[filesArray.length - 1].id + 1 : 1;
    const fileToAdd = {
        id: newId,
        name: newFile.name,
        content: newFile.content
    };

    filesArray.push(fileToAdd);
    return res.send(`File with id ${newId} has been added.`);
});

app.listen(3000, () => {
  console.log('Server is running on port 3000');
});