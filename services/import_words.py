import requests
import sqlite3
import time

API_URL = "http://localhost:8000/translate"
DB_NAME = "vocabulary.db"
WORD_FILE = "word_set.txt"


def init_db():
    conn = sqlite3.connect(DB_NAME)

    conn.execute("""
    CREATE TABLE IF NOT EXISTS vocabulary (
        english TEXT PRIMARY KEY,
        translation TEXT NOT NULL,
        sentence_es TEXT NOT NULL,
        sentence_en TEXT NOT NULL
    )
    """)

    conn.commit()
    conn.close()


def word_exists(word):
    conn = sqlite3.connect(DB_NAME)

    cursor = conn.cursor()

    cursor.execute(
        "SELECT 1 FROM vocabulary WHERE english = ?",
        (word.lower(),)
    )

    exists = cursor.fetchone() is not None

    conn.close()

    return exists


def save_word(word, data):
    conn = sqlite3.connect(DB_NAME)

    conn.execute("""
    INSERT OR REPLACE INTO vocabulary
    (english, translation, sentence_es, sentence_en)
    VALUES (?, ?, ?, ?)
    """, (
        word.lower(),
        data["translation"],
        data["sentence_es"],
        data["sentence_en"]
    ))

    conn.commit()
    conn.close()


def load_words():
    with open(WORD_FILE, "r", encoding="utf-8") as f:
        return [
            line.strip()
            for line in f
            if line.strip()
        ]


def generate_word(word):
    response = requests.post(
        API_URL,
        json={"word": word},
        timeout=180
    )

    response.raise_for_status()

    data = response.json()

    required_fields = [
        "translation",
        "sentence_es",
        "sentence_en"
    ]

    for field in required_fields:
        if field not in data:
            raise ValueError(
                f"Missing field '{field}'"
            )

    return data


def main():
    init_db()

    words = load_words()

    total = len(words)

    print(f"Loaded {total} words")
    print()

    success_count = 0
    skip_count = 0
    error_count = 0

    for i, word in enumerate(words, start=1):

        if word_exists(word):
            skip_count += 1

            print(
                f"[{i}/{total}] "
                f"SKIP "
                f"{word}"
            )

            continue

        try:
            data = generate_word(word)

            save_word(word, data)

            success_count += 1

            print(
                f"[{i}/{total}] "
                f"OK "
                f"{word} -> "
                f"{data['translation']}"
            )

            time.sleep(0.2)

        except Exception as e:
            error_count += 1

            print(
                f"[{i}/{total}] "
                f"ERROR "
                f"{word}"
            )

            print(e)

    print()
    print("=" * 50)
    print("IMPORT COMPLETE")
    print("=" * 50)
    print(f"Imported : {success_count}")
    print(f"Skipped  : {skip_count}")
    print(f"Errors   : {error_count}")


if __name__ == "__main__":
    main()