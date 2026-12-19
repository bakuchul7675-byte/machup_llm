from fastapi import FastAPI
from pydantic import BaseModel
import requests

app = FastAPI()

OLLAMA_URL = "http://localhost:11434/api/chat"
MODEL_NAME = "depression-bot"

SYSTEM_PROMPT = "당신은 공감적이고 비판단적인 정신건강 지원 챗봇입니다. 진단을 내리지 않고, 위기 신호가 보이면 전문기관을 안내합니다."

CRISIS_KEYWORDS = [
    "살기 싫", "살기싫", "죽고 싶", "죽고싶", "자살", "자해",
    "사라지고 싶", "사라지고싶", "그만 살고", "그만살고", "죽을까",
]

CRISIS_RESPONSE = (
    "많이 힘드신 것 같아요. 혼자 견디지 않으셔도 돼요.\n"
    "지금 많이 위급하게 느껴지신다면, 아래로 바로 연락해보세요:\n"
    "☎ 자살예방상담전화 109 (24시간)\n"
    "☎ 정신건강위기상담전화 1577-0199\n\n"
    "괜찮으시다면 어떤 일이 있으셨는지 조금 더 얘기해주실 수 있나요?"
)

def check_crisis(user_input: str) -> bool:
    return any(keyword in user_input for keyword in CRISIS_KEYWORDS)

sessions = {}

class ChatRequest(BaseModel):
    session_id: str
    message: str

@app.post("/chat")
def chat_endpoint(req: ChatRequest):
    if req.session_id not in sessions:
        sessions[req.session_id] = [{"role": "system", "content": SYSTEM_PROMPT}]

    conversation = sessions[req.session_id]
    conversation.append({"role": "user", "content": req.message})

    if check_crisis(req.message):
        response_text = CRISIS_RESPONSE
    else:
        res = requests.post(OLLAMA_URL, json={
            "model": MODEL_NAME,
            "messages": conversation,
            "stream": False,
        })
        response_text = res.json()["message"]["content"]

    conversation.append({"role": "assistant", "content": response_text})

    if len(conversation) > 20:
        sessions[req.session_id] = [conversation[0]] + conversation[-18:]

    return {"response": response_text}

@app.get("/health")
def health_check():
    return {"status": "ok"}
