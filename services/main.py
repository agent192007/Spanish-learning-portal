from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
import ollama
import sqlite3
import json

app = FastAPI(
    title="Spanish Dictionary API",
    version="1.0.0"
)

MODEL_NAME = "gemma3:12b"

DB_NAME = "vocabulary.db"

VALID_CATEGORIES = {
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
}


def init_db():
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS vocabulary (
        english TEXT PRIMARY KEY,
        translation TEXT NOT NULL,
        sentence_es TEXT NOT NULL,
        sentence_en TEXT NOT NULL
    )
    """)

    conn.commit()
    conn.close()


init_db()

def get_word(word):
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()

    cursor.execute(
    """
    SELECT category, translation, sentence_es, sentence_en
    FROM vocabulary
    WHERE english = ?
    """,
    (word.lower(),)
)

    row = cursor.fetchone()

    conn.close()

    if row:
        return {
            "category": row[0],
            "translation": row[1],
            "sentence_es": row[2],
            "sentence_en": row[3]
        }

    return None


def save_word(word, result):
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()

    cursor.execute("""
    INSERT OR REPLACE INTO vocabulary
    (
        english,
        category,
        translation,
        sentence_es,
        sentence_en
    )
    VALUES (?, ?, ?, ?, ?)
    """, (
        word.lower(),
        result["category"],
        result["translation"],
        result["sentence_es"],
        result["sentence_en"]
    ))

    conn.commit()
    conn.close()

SYSTEM_PROMPT = """
You are a Spanish dictionary API.

The user will provide exactly one English word.

Translate the word into Spanish.

Choose exactly ONE category from this list:

* greetings
* personal_details
* nationalities
* numbers
* professions
* days_of_week
* months
* countries
* cities
* home
* colors
* family
* directions
* time
* activities
* weather
* description
* daily_routine
* objects
* food_and_drinks
* restaurant
* university
* building
* verbs
* general_vocabulary

Category Rules:

* All action words belong to "verbs".
* Physical items that do not clearly belong elsewhere belong to "objects".
* Words describing appearance, personality, size, quality, or characteristics belong to "description".
* If no category is a strong match, use "general_vocabulary".

Translation Rules:

1. If the Spanish translation is a noun, include the correct article.
   Examples:

   * house -> la casa
   * book -> el libro
   * water -> el agua

2. If the translation is not a noun, do not include an article.
   Examples:

   * run -> correr
   * happy -> feliz

3. Generate one simple Spanish sentence using the translated word.

4. Generate the English translation of that sentence.

5. Return ONLY valid JSON.

Return exactly:

{
"category": "",
"translation": "",
"sentence_es": "",
"sentence_en": ""
}

"""


class WordRequest(BaseModel):
    word: str


@app.get("/")
def home():
    return {
        "status": "running",
        "model": MODEL_NAME
    }

@app.get("/words")
def get_words(category: str | None = None):

    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row

    cursor = conn.cursor()

    if category and category != "all":

        cursor.execute("""
            SELECT english,
                   translation,
                   category
            FROM vocabulary
            WHERE category = ?
            ORDER BY RANDOM()
            LIMIT 100
        """, (category,))

    else:

        cursor.execute("""
            SELECT english,
                   translation,
                   category
            FROM vocabulary
            ORDER BY RANDOM()
            LIMIT 100
        """)

    rows = [dict(row) for row in cursor.fetchall()]

    conn.close()

    return rows


@app.post("/translate")
def translate(req: WordRequest):

    cached = get_word(req.word)

    if cached:
        return {
            "source": "database",
            **cached
        }

    try:
        response = ollama.chat(
            model=MODEL_NAME,
            format="json",
            options={
                "temperature": 0.1
            },
            messages=[
                {
                    "role": "system",
                    "content": SYSTEM_PROMPT
                },
                {
                    "role": "user",
                    "content": req.word.strip()
                }
            ]
        )

        result = json.loads(response["message"]["content"])

        if result["category"] not in VALID_CATEGORIES:
            result["category"] = "general_vocabulary"

        save_word(req.word, result)

        return {
            "source": "llm",
            **result
        }

    except json.JSONDecodeError:
        raise HTTPException(
            status_code=500,
            detail="Model returned invalid JSON"
        )

    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=str(e)
        )

@app.get("/random")
def random_word():

    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row

    cursor = conn.cursor()

    cursor.execute("""
        SELECT english,
               category,
               translation,
               sentence_es,
               sentence_en
        FROM vocabulary
        ORDER BY RANDOM()
        LIMIT 1
    """)

    row = cursor.fetchone()

    conn.close()

    if row is None:
        raise HTTPException(status_code=404, detail="Database is empty")

    return dict(row)

    
if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=True
    )