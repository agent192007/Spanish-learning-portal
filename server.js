const express = require("express");
const cors = require("cors");
const { getWord } = require("./services/wiktionary");

const app = express();

app.use(cors());
app.use(express.json());

app.get("/", (req, res) => {
    res.json({
        message: "Spanish AI Backend Running"
    });
});

app.get("/analyze/:word", (req, res) => {

    const word = req.params.word;

    res.json({
        english: word,
        spanish: "placeholder",
        type: "unknown",
        category: "basic",
        example: "placeholder"
    });

});

app.get("/wiki/:word", async (req, res) => {
    const data = await getWord(req.params.word);

    console.log(JSON.stringify(data, null, 2));

    res.json(data);
});

app.listen(3000, () => {
    console.log("Server running on port 3000");
});