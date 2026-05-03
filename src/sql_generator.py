import json
import os
import sys
import mysql.connector
from dotenv import load_dotenv

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from gemini_client import ask_gemini

load_dotenv()

def generate_sql(context, question):
    prompt = f"""Tu esi MySQL eksperts. 
Tev ir šāda datubāzes struktūra:

{context}

Lietotāja jautājums: {question}

Uzģenerē MySQL SELECT vaicājumu kas atbild uz šo jautājumu ar agregētiem datiem.
Atbildi TIKAI ar JSON formātā, bez papildus teksta:
{{"title": "vaicājuma nosaukums", "sql": "SELECT ..."}}"""

    response = ask_gemini(prompt)
    response = response.strip().replace("```json", "").replace("```", "").strip()
    return json.loads(response)

def run_query(sql):
    conn = mysql.connector.connect(
        host=os.getenv("DB_HOST"),
        port=int(os.getenv("DB_PORT", 3306)),
        user=os.getenv("DB_USER"),
        password=os.getenv("DB_PASSWORD"),
        database=os.getenv("DB_NAME")
    )
    cursor = conn.cursor(dictionary=True)
    cursor.execute(sql)
    rows = cursor.fetchall()
    cursor.close()
    conn.close()
    return rows

if __name__ == "__main__":
    with open("output/context.txt", encoding="utf-8") as f:
        context = f.read()

    question = "Parādi kopējo maksājumu summu pa valūtām"
    print(f"Jautājums: {question}\n")

    query = generate_sql(context, question)
    print(f"Nosaukums: {query['title']}")
    print(f"SQL: {query['sql']}\n")

    rows = run_query(query['sql'])
    print(f"Rezultāti ({len(rows)} rindas):")
    for row in rows:
        print(" ", row)

    os.makedirs("output", exist_ok=True)
    with open("output/query_results.json", "w", encoding="utf-8") as f:
        json.dump({"title": query["title"], "sql": query["sql"], "rows": rows},
                  f, indent=2, ensure_ascii=False, default=str)
    print("\n✅ Rezultāti saglabāti: output/query_results.json")