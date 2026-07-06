import os
from dotenv import load_dotenv
from google import genai

def main():
    print("--- Environment Check ---")
    load_dotenv()
    api_key = os.environ.get("GOOGLE_API_KEY")
    
    if not api_key:
        print("❌ GOOGLE_API_KEY not found in environment!")
        return
        
    print(f"✅ GOOGLE_API_KEY loaded (starts with: {api_key[:10]}...)")
    
    print("\n--- Gemini API Check ---")
    try:
        client = genai.Client()
        response = client.models.generate_content(
            model='gemini-2.5-flash',
            contents='Return exactly the phrase: Gemini call successful'
        )
        print(f"✅ Gemini call successful!")
        print(f"🤖 Response: {response.text.strip()}")
    except Exception as e:
        print(f"❌ Error invoking Gemini API: {e}")

if __name__ == '__main__':
    main()
