import os
import json
import time
import google.generativeai as genai
from dotenv import load_dotenv

load_dotenv()

api_key = os.getenv("GEMINI_API_KEY")
if api_key:
    genai.configure(api_key=api_key)
else:
    print("⚠️ GEMINI_API_KEY not found in .env. Sentiment analysis will fail.")

def analyze_sentiment(text):
    if not api_key:
        return {"error": "Missing GEMINI_API_KEY"}

    print(f"🧠 Sending text to Gemini for analysis...")
    
    model = genai.GenerativeModel('gemini-2.0-flash-lite')
    
    prompt = f"""
    Analyze the following call transcript and provide structured JSON output.
    
    Transcript:
    "{text}"
    
    Output format (JSON only):
    {{
        "sentiment_score": <float between -1.0 (negative) and 1.0 (positive)>,
        "sentiment_label": "<"Positive", "Negative", or "Neutral">",
        "key_topics": ["<topic1>", "<topic2>", ...],
        "word_count": <integer>,
        "call_duration_seconds": <estimate based on word count, approx 150 words per minute>,
        "summary": "<brief summary of the call>"
    }}
    """

    max_retries = 3
    retry_delay = 10  

    for attempt in range(max_retries):
        try:
            response = model.generate_content(prompt)
            
            clean_response = response.text.replace('```json', '').replace('```', '').strip()
            analytics = json.loads(clean_response)
            return analytics

        except Exception as e:
            error_str = str(e)
            if "429" in error_str or "Quota exceeded" in error_str:
                if attempt < max_retries - 1:
                    print(f"⚠️ Quota exceeded. Retrying in {retry_delay} seconds... (Attempt {attempt + 1}/{max_retries})")
                    time.sleep(retry_delay)
                    retry_delay *= 2  
                else:
                    print(f"❌ Max retries reached. Quota error: {e}")
                    return {"error": "Gemini API Quota Exceeded. Please try again later."}
            else:
                print(f"❌ Error during Gemini analysis: {e}")
                return {"error": str(e)}

def get_sentiment_analytics(transcript_file_path):
    try:
        with open(transcript_file_path, 'r', encoding='utf-8') as f:
            text = f.read()
        return analyze_sentiment(text)
    except FileNotFoundError:
        return {"error": "Transcript not found."}
    except Exception as e:
        return {"error": str(e)}
