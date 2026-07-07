from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from pydantic import BaseModel
from fastapi.templating import Jinja2Templates
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from memory_manager import get_or_create_memory
from engine import start_engine

app = FastAPI()
templates = Jinja2Templates(directory="templates")
app.mount("/static", StaticFiles(directory="static"), name="static")

class ChatRequest(BaseModel):
    session_id: str
    message: str

@app.get("/", response_class=HTMLResponse)
async def get_chat_page(request: Request):

    return templates.TemplateResponse(
        request=request, 
        name="chat.html", 
        context={"request": request}
    )


@app.post("/chat")
async def chat(request: ChatRequest):
    memory = get_or_create_memory(request.session_id)
    chat_engine = start_engine(memory)
    response = chat_engine.chat(request.message)
    # FIX: 
    # 1. response.response use kiya kyuki raw response object (AgentChatResponse) JSON serializable nahi tha.
    # 2. Key name "reply" diya kyuki chat.html script response me data.reply expect kar rahi hai.
    return JSONResponse(content={"reply": response.response})


