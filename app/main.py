from fastapi import FastAPI
from contextlib import contextmanager
from pydantic import BaseModel
from fastapi.middleware.cors import CORSMiddleware
from dotenv import load_dotenv
from groq import Groq
import os
import sqlite3

load_dotenv()
@contextmanager
def get_db():
    conn = sqlite3.connect("chat.db", timeout=10, check_same_thread=False)
    cursor = conn.cursor()
    try:
        yield cursor
        conn.commit()
    finally:
        conn.close()


client = Groq(api_key=os.getenv("GROQ_API_KEY"))

conn = sqlite3.connect("chat.db")
cursor = conn.cursor()

cursor.execute("""
CREATE TABLE IF NOT EXISTS messages (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    role TEXT,
    message TEXT
)
""")
conn.commit()
conn.close()

app = FastAPI()

#Backend memory
chat_history = []

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class ChatRequest(BaseModel):
    message:str

@app.get("/")
def home():
    return {"message":"Knowledge Chatbot API is running"}

@app.post("/chat")
def chat(request: ChatRequest):

    
    #Store user message
    with get_db() as cursor:
        cursor.execute(
        "INSERT INTO messages (role,message) VALUES (?,?)",
        ("user",request.message)
    )

    #Bot reply text
    bot_reply_text = get_ai_response(request.message)

    #Save Bot message
    with get_db() as cursor:
        cursor.execute(
        "INSERT INTO messages (role,message) VALUES (?,?)",
        ("assistant","bot_reply")
    )

    
    #Respond
    return{
        "response": bot_reply_text
    }
@app.get("/history")
def get_history():
    return chat_history

@app.get("/history")
def history():
    conn = sqlite3.connect("chat.db")
    cursor = conn.cursor()

    cursor.execute("SELECT role,message FROM messages")
    rows = cursor.fetchall()

    conn.close()

    return [
        {"role":r[0],"message":r[1]}
        for r in rows
    ]

def get_ai_response(user_message):
    response =client.chat.completions.create(
        model="llama-3.1-8b-instant",
        messages =[
            {
                "role":"system",
                "content": "You are helpful assistant for a chatbot project."
            },
            {
                "role" : "user",
                "content" :user_message
            }
        ]
    )
    return response.choices[0].message.content