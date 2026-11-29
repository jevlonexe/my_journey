from dotenv import load_dotenv
from google import genai
from pydantic import BaseModel
from fastapi import FastAPI, HTTPException

load_dotenv()
client = genai.Client()

app = FastAPI( title ="My first AI Backend")

class PromptRequest(BaseModel):
    prompt: str

@app.get("/")
def Health_Check():
    return {"Status":"Online", "Message":"AI chatbot is online."}

@app.post("/Ask")
def Ask_Gemini(request: PromptRequest):
    try:
        response = client.models.generate_content(
        model= "gemini-3.5-flash-lite",
        contents= request.prompt,
        )
        return {
            "prompt" : request.prompt,
            "answer" : response.text
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))