import sys
import os
import traceback
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from fastapi import FastAPI, UploadFile, File
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from pydantic import BaseModel
from dotenv import load_dotenv
import tempfile
from openai import OpenAI

load_dotenv()

from core import (
    CommandParser,
    YouTubeHandler,
    WebHandler,
    SystemHandler,
    AIChatHandler,
    MemoryHandler,
    CommandListHandler,
    WebSearchHandler,
)
from core.command_parser import Intent

app = FastAPI(title="A.R.I.D.A API")


@app.exception_handler(Exception)
async def global_exception_handler(request, exc):
    tb = traceback.format_exc()
    with open(os.path.join(os.path.dirname(__file__), "chat_error.log"), "w") as f:
        f.write(f"Request: {request.method} {request.url}\n{tb}")
    return JSONResponse(status_code=500, content={"detail": str(exc)})

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

parser = CommandParser()
youtube = YouTubeHandler()
web = WebHandler()
system = SystemHandler()
ai_chat = AIChatHandler()
memory = MemoryHandler()
commands = CommandListHandler()
web_search = WebSearchHandler()


# ─── Models ───────────────────────────────────────────────

class ChatRequest(BaseModel):
    message: str
    conversationId: str | None = None
    modelMode: str | None = None


class ChatAction(BaseModel):
    type: str
    url: str = ""
    command: str = ""
    result: str = ""


class ChatResponse(BaseModel):
    response: str
    intent: str
    actions: list[ChatAction] = []
    conversationId: str = ""
    searchedWeb: bool = False
    model: str = ""
    toolExecuted: bool = False


class TranscribeResponse(BaseModel):
    text: str


class ConversationCreate(BaseModel):
    title: str = "New chat"


class ConversationOut(BaseModel):
    id: str
    title: str
    createdAt: str


class ConversationDetail(BaseModel):
    id: str
    title: str
    messages: list[dict]
    createdAt: str


# ─── Health ───────────────────────────────────────────────

@app.get("/api/health")
def health():
    return {"status": "ok", "name": "A.R.I.D.A", "version": "1.0.0"}


# ─── Transcription ────────────────────────────────────────

@app.post("/api/transcribe", response_model=TranscribeResponse)
async def transcribe_audio(file: UploadFile = File(...)):
    groq_key = os.environ.get("GROQ_API_KEY", "")
    client = OpenAI(api_key=groq_key, base_url="https://api.groq.com/openai/v1")

    suffix = os.path.splitext(file.filename or "audio.wav")[1] or ".wav"
    with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as tmp:
        content = await file.read()
        tmp.write(content)
        tmp_path = tmp.name

    try:
        with open(tmp_path, "rb") as audio_file:
            result = client.audio.transcriptions.create(
                model="whisper-large-v3",
                file=audio_file,
            )
        return TranscribeResponse(text=result.text)
    finally:
        os.unlink(tmp_path)


# ─── Conversations ────────────────────────────────────────

@app.get("/api/conversations", response_model=list[ConversationOut])
def list_conversations():
    return memory.list_conversations()


@app.post("/api/conversations", response_model=ConversationOut)
def create_conversation(req: ConversationCreate):
    return memory.create_conversation(req.title)


@app.get("/api/conversations/{conv_id}", response_model=ConversationDetail)
def get_conversation(conv_id: str):
    conv = memory.get_conversation(conv_id)
    if not conv:
        return {"error": "not found"}
    return conv


@app.delete("/api/conversations/{conv_id}")
def delete_conversation(conv_id: str):
    deleted = memory.delete_conversation(conv_id)
    return {"deleted": deleted}


# ─── Chat ─────────────────────────────────────────────────

@app.post("/api/chat", response_model=ChatResponse)
def chat(req: ChatRequest):
    try:
        return _handle_chat(req)
    except Exception as e:
        tb = traceback.format_exc()
        with open(os.path.join(os.path.dirname(__file__), "chat_error.log"), "w") as f:
            f.write(tb)
        traceback.print_exc()
        raise


def _handle_chat(req: ChatRequest) -> ChatResponse:
    intent, query = parser.parse(req.message)
    actions = []
    conv_id = req.conversationId or ""
    search_context = None
    searched = False
    used_model = ""
    tool_executed = False

    # Auto-create conversation if none provided
    if not conv_id:
        conv = memory.create_conversation(req.message[:50])
        conv_id = conv["id"]

    if intent == Intent.YOUTUBE:
        search_term = parser.extract_search_term(query) if query else req.message
        response, url = youtube.search_and_play(search_term)
        if url:
            actions.append(ChatAction(type="open_url", url=url))
    elif intent == Intent.WEB_OPEN:
        response, url = web.open_website(query)
        if url:
            actions.append(ChatAction(type="open_url", url=url))
    elif intent == Intent.TIME:
        response = system.get_time()
    elif intent == Intent.DATE:
        response = system.get_date()
    elif intent == Intent.SYSTEM_INFO:
        response = system.get_system_info()
    elif intent == Intent.MEMORY_SAVE:
        response = memory.save_fact(query)
    elif intent == Intent.MEMORY_RECALL:
        if "what do you know about me" in req.message.lower():
            response = memory.recall_facts()
        else:
            response = memory.search_memory(query)
    elif intent == Intent.COMMANDS:
        response = commands.get_commands()
    elif intent == Intent.AI_CHAT:
        history = memory.get_conversation_history(conv_id)
        response, used_model, tool_actions = ai_chat.chat(
            req.message, history, model_mode=req.modelMode
        )

        # Map tool_actions to ChatAction objects
        if tool_actions:
            tool_executed = True
            for ta in tool_actions:
                action_type = f"tool_{ta['tool']}"
                actions.append(ChatAction(
                    type=action_type,
                    command=str(ta.get("arguments", {})),
                    result=ta.get("result", ""),
                ))

        if ai_chat._signals_uncertainty(response):
            try:
                search_context, did_search = web_search.search_and_summarize(req.message)
                if did_search:
                    response, used_model, _ = ai_chat.chat(
                        req.message, history, search_context, model_mode=req.modelMode
                    )
                    searched = True
            except Exception:
                pass
    else:
        response, used_model, _ = ai_chat.chat(req.message, model_mode=req.modelMode)

    # Save messages to conversation
    memory.save_message_to_conversation(conv_id, "user", req.message)
    memory.save_message_to_conversation(conv_id, "assistant", response)

    return ChatResponse(
        response=response,
        intent=intent.value,
        actions=actions,
        conversationId=conv_id,
        searchedWeb=searched if intent == Intent.AI_CHAT else False,
        model=used_model,
        toolExecuted=tool_executed,
    )


# ─── Commands & Memory ───────────────────────────────────

@app.get("/api/commands")
def list_commands():
    return {"commands": commands.COMMANDS}


@app.delete("/api/memory")
def clear_memory():
    memory.clear_memory()
    return {"status": "cleared"}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
