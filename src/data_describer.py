import json
import os
import sys
from dotenv import load_dotenv

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from gemini_client import ask_gemini

load_dotenv()

def describe_results(context, results, question):
    prompt = f"""Tu esi datu analītiķis. Apraksti šos datus latviski vienkāršā valodā.

Datubāzes struktūra:
{context}

Lietotāja jautājums: {question}

Vaicājuma rezultāti:
{json.dumps(results, indent=2, ensure_ascii=False, default=str)}

Uzraksti īsu, skaidru analīzi (3-5 teikumi). Piemin konkrētus skaitļus."""

    return ask_gemini(prompt)

if __name__ == "__main__":
    with open("output/context.txt", encoding="utf-8") as f:
        context = f.read()

    with open("output/query_results.json", encoding="utf-8") as f:
        results = json.load(f)

    question = "Parādi kopējo maksājumu summu pa valūtām"

    print("Ģenerēju aprakstu...\n")
    description = describe_results(context, results, question)

    print(description)

    with open("output/report.md", "w", encoding="utf-8") as f:
        f.write(description)

    print("\n✅ Apraksts saglabāts: output/report.md")