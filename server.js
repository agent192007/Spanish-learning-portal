const express = require("express");
const cors = require("cors");
const path = require("path");

const { getWord } = require("./services/wiktionary");

const app = express();

const CATEGORIES = [
    "all",
    "greetings",
    "personal_details",
    "nationalities",
    "numbers",
    "professions",
    "days_of_week",
    "months",
    "countries",
    "cities",
    "home",
    "colors",
    "family",
    "directions",
    "time",
    "activities",
    "weather",
    "description",
    "daily_routine",
    "objects",
    "food_and_drinks",
    "restaurant",
    "university",
    "building",
    "verbs",
    "general_vocabulary"
];

app.use(cors());
app.use(express.json());

app.use(
    express.static(
        path.join(__dirname, "public")
    )
);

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

app.get('/api/dictionary/:word', async (req, res) => {

    try {

        const response = await fetch(
            `http://127.0.0.1:8000/translate`,
            {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json'
                },
                body: JSON.stringify({
                    word: req.params.word
                })
            }
        );

        const data = await response.json();

        res.json(data);

    } catch (err) {

        res.status(500).json({
            error: err.message
        });

    }

});

app.get('/api/words', async (req, res) => {

    try {

        const category = req.query.category;

        let url =
            'http://127.0.0.1:8000/words';

        if (category) {
            url +=
                `?category=${encodeURIComponent(category)}`;
        }

        const response = await fetch(url);

        const data = await response.json();

        res.json(data);

    } catch (err) {

        res.status(500).json({
            error: err.message
        });

    }

});

app.get('/api/random', async (req, res) => {

    try {

        const response = await fetch(
            'http://127.0.0.1:8000/random'
        );

        const data = await response.json();

        res.json(data);

    } catch (err) {

        res.status(500).json({
            error: err.message
        });

    }

});

app.listen(3000, () => {
    console.log("Server running on port 3000");
});