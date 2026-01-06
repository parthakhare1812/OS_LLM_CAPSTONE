from fastapi import FastAPI
from fastapi.responses import HTMLResponse
from openai import OpenAI

app = FastAPI()
client = OpenAI()

@app.get("/generate_ui")
def generate_interface(intent: str):
    """
    User: "I need to calculate my mortgage."
    OS: Generates a Mortgage Calculator React Component on the fly.
    """
    prompt = f"""
    You are the UI Renderer of an AI OS.
    User intent: "{intent}"
    
    Generate a single-file HTML/JS application (using Tailwind CSS) that fulfills this specific need.
    Return ONLY raw HTML code.
    """
    
    response = client.chat.completions.create(
        model="gpt-4o",
        messages=[{"role": "user", "content": prompt}]
    )
    
    html_content = response.choices[0].message.content.replace("```html", "").replace("```", "")
    return HTMLResponse(content=html_content, status_code=200)

# Run: uvicorn ui.gen_ui_server:app --reload
# Visit: http://localhost:8000/generate_ui?intent=Make%20a%20pomodoro%20timer