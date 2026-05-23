import { useState,useRef, useEffect } from 'react'
import './App.css'

function App(){

  const [message,setMessage] = useState("");
  const [messages,setMessages] = useState([]);
  const [loading,setLoading] = useState(false);

  const chatRef = useRef(null);

  useEffect(()=>{
    chatRef.current?.scrollTo(0,chatRef.current.scrollHeight);
  },[messages,loading]);

  async function sendMessage() {

  if (message.trim() === "") return;

  const userMessage = message;

  // 1. Add user message immediately
  setMessages(prev => [
    ...prev,
    { role: "user", text: userMessage }
  ]);

  setMessage("");
  setLoading(true);

  // 2. Send to backend
  const res = await fetch("http://127.0.0.1:8000/chat", {
    method: "POST",
    headers: {
      "Content-Type": "application/json"
    },
    body: JSON.stringify({
      message: userMessage
    })
  });

  const data = await res.json();

  // 3. Add bot response
  setMessages(prev => [
    ...prev,
    { role: "bot", text: data.response }
  ]);
  setLoading(false);
}





    return (
    <div className="app">

      <div className="chat-container" ref={chatRef}>

        {messages.map((msg, i) => (
          <div
            key={i}
            className={`message ${msg.role}`}
          >
            {msg.text}
          </div>
        ))}

        {loading && (
          <div className="message bot">
            Bot is typing...
          </div>
        )}

      </div>

      <div className="input-area">
        <input
          value={message}
          onChange={(e) => setMessage(e.target.value)}
          placeholder="Type your message..."
          onKeyDown={(e) => {
          if (e.key === "Enter") {
          sendMessage();
         }} }/>

        <button onClick={sendMessage}>
          Send
        </button>
      </div>

    </div>
  );

}
export default App
