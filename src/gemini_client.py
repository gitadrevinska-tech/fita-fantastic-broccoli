import requests
import os
from dotenv import load_dotenv

load_dotenv()

def ask_gemini(prompt):
    api_key = os.getenv("OPENROUTER_API_KEY")
    url = "https://openrouter.ai/api/v1/chat/completions"
    headers = {
        "Content-Type": "application/json",
        "Authorization": "Bearer " + api_key
    }
    payload = {
        "model": "google/gemini-2.0-flash-lite-001",
        "messages": [{"role": "user", "content": prompt}]
    }
    response = requests.post(url, headers=headers, json=payload, timeout=30)
    print("Status:", response.status_code)
    if response.status_code == 200:
        return response.json()['choices'][0]['message']['content']
    else:
        print("Kļūda:", response.text[:300])
        return None

if __name__ == "__main__":
    print("Pārbaudu Gemini savienojumu...")
    atbilde = ask_gemini("Atbildi latviski: ko dara datu analītiķis?")
    print("\nGemini atbilde:")
    print(atbilde)