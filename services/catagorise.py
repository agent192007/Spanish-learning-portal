import sqlite3
import json
import ollama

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

SYSTEM_PROMPT = """
You are categorizing vocabulary for a Spanish learning application.

You will receive:

- English word
- Spanish translation

Choose EXACTLY ONE category from this list:

greetings
personal_details
nationalities
numbers
professions
days_of_week
months
countries
cities
home
colors
family
directions
time
activities
weather
description
daily_routine
objects
food_and_drinks
restaurant
university
building
verbs
general_vocabulary

Rules:

- Never invent a category.
- Prefer a specific category instead of general_vocabulary.
- Use general_vocabulary ONLY if no other category fits.

Important guidelines:

- Verbs and actions -> verbs
- Rooms, furniture, household items -> home
- Buildings -> building
- Countries -> countries
- Cities -> cities
- Family members -> family
- Food and drinks -> food_and_drinks
- University terms -> university
- Restaurant terms -> restaurant
- Weather words -> weather
- Directions -> directions
- Colors -> colors
- Months -> months
- Days -> days_of_week
- Numbers -> numbers
- Jobs -> professions
- Nationalities -> nationalities
- Greetings -> greetings
- Time expressions -> time
- Daily habits -> daily_routine
- Physical objects not fitting elsewhere -> objects
- Adjectives describing appearance, size, quality, emotion, etc. -> description

Return ONLY JSON:

{
    "category": ""
}
"""

conn = sqlite3.connect(DB_NAME)
conn.row_factory = sqlite3.Row

cursor = conn.cursor()

cursor.execute("""
SELECT english, translation
FROM vocabulary
WHERE category='general_vocabulary'
ORDER BY english
""")

rows = cursor.fetchall()

total = len(rows)

print(f"\nFound {total} words to recategorize.\n")

updated = 0

for i, row in enumerate(rows, start=1):

    english = row["english"]
    translation = row["translation"]

    print(f"[{i}/{total}] {english}")

    try:

        prompt = f"""
English: {english}
Spanish: {translation}
"""

        response = ollama.chat(
            model=MODEL_NAME,
            format="json",
            options={
                "temperature": 0
            },
            messages=[
                {
                    "role": "system",
                    "content": SYSTEM_PROMPT
                },
                {
                    "role": "user",
                    "content": prompt
                }
            ]
        )

        result = json.loads(
            response["message"]["content"]
        )

        category = result.get(
            "category",
            "general_vocabulary"
        )

        if category not in VALID_CATEGORIES:
            category = "general_vocabulary"

        cursor.execute("""
        UPDATE vocabulary
        SET category=?
        WHERE english=?
        """, (
            category,
            english
        ))

        conn.commit()

        updated += 1

        print(f"    ✓ {category}")

    except Exception as e:

        print(f"    ✗ ERROR: {e}")

conn.close()

print("\n==============================")
print(f"Updated {updated} words.")
print("==============================")