
from dotenv import load_dotenv
load_dotenv()
import os
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field
from anthropic import Anthropic, APIError

app = FastAPI(title="Claude Microservice")
client = Anthropic(api_key=os.getenv("ANTHROPIC_API_KEY"))

class ChatRequest(BaseModel):
    message: str = Field(..., min_length=1, max_length=4000)
    system: str = Field(default="You are a helpful assistant.", max_length=1000)

class ChatResponse(BaseModel):
    reply: str
    tokens_used: int

@app.post("/chat", response_model=ChatResponse)
async def chat(req: ChatRequest):
    try:
        response = client.messages.create(
            model="claude-opus-4-5",
            max_tokens=1024,
            system=req.system,
            messages=[{"role": "user", "content": req.message}]
        )
        return ChatResponse(
            reply=response.content[0].text,
            tokens_used=response.usage.input_tokens + response.usage.output_tokens
        )
    except APIError as e:
        raise HTTPException(status_code=502, detail=f"Claude API error: {str(e)}")

@app.get("/health")
def health():
    return {"status": "ok", "model": "claude-opus-4-5"}