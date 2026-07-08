from fastapi import FastAPI, Request , File, UploadFile,Form
from fastapi.responses import JSONResponse
from pydantic import BaseModel
from fastapi.templating import Jinja2Templates
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from memory_manager import get_or_create_memory
from engine import start_engine
import PyPDF2
import io
from typing import Optional

app = FastAPI()
templates = Jinja2Templates(directory="templates")
app.mount("/static", StaticFiles(directory="static"), name="static")

@app.get("/", response_class=HTMLResponse)
async def get_chat_page(request: Request):

    return templates.TemplateResponse(
        request=request, 
        name="chat.html", 
        context={"request": request}
    )


@app.post("/chat")
async def chat(
    session_id: str = Form("user_session_1"), 
    message: str = Form("Maine ek document upload kiya hai. Kripya isko padhein aur iske basis par mujhe legal advice ya summary dein."), 
    file: UploadFile = File(None)
    ):
    final_prompt = message
    if file:
        file_content = await file.read()

        if file.filename.endswith('.pdf'):
            pdf_reader = PyPDF2.PdfReader(io.BytesIO(file_content))
            pdf_content =""
            for page in pdf_reader.pages:
                pdf_content = pdf_content + page.extract_text()

            final_prompt = f"User Query: {message}\n\nDocument Context:\n{pdf_content}"

        elif file.filename.endswith('.txt'):
            extracted_text = file_content.decode('utf-8')
            final_prompt = f"User Query: {message}\n\nDocument Context:\n{extracted_text}"
    memory = get_or_create_memory(session_id)
    chat_engine = start_engine(memory)
    response = chat_engine.chat(final_prompt)
    # FIX: 
    # 1. response.response use kiya kyuki raw response object (AgentChatResponse) JSON serializable nahi tha.
    # 2. Key name "reply" diya kyuki chat.html script response me data.reply expect kar rahi hai.
    return JSONResponse(content={"reply": response.response})


