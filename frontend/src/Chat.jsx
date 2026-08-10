import { useState } from "react";
import axios from "axios";

const API = "http://127.0.0.1:8000";

function Chat({
  session,
  messages,
  setMessages,
  refreshSidebar,
}) {
  const [input, setInput] = useState("");

  const [loading, setLoading] = useState(false);

  const sendMessage = async () => {
    if (!input.trim()) return;

    if (!session) {
      alert("Create a new chat first.");
      return;
    }

    setLoading(true);

    try {
      const res = await axios.post(`${API}/chat`, {
        session: session,
        message: input,
      });

      setMessages([
        ...messages,
        {
          user: input,
          bot: res.data.answer,
        },
      ]);

      setInput("");

      refreshSidebar();
    } catch (err) {
      console.log(err);
      alert("Backend Error");
    }

    setLoading(false);
  };

  const editMessage = async (index) => {
    const newText = prompt(
      "Edit your message",
      messages[index].user
    );

    if (!newText) return;

    try {
      const res = await axios.post(`${API}/edit`, {
        session: session,
        index: index * 2,
        text: newText,
      });

      const history = [];

      for (let i = 0; i < res.data.messages.length; i += 2) {
        history.push({
          user: res.data.messages[i][1],
          bot:
            res.data.messages[i + 1]
              ? res.data.messages[i + 1][1]
              : "",
        });
      }

      setMessages(history);

      refreshSidebar();
    } catch (err) {
      console.log(err);
    }
  };

  return (
    <div className="chat-container">
      <div className="messages">
        {messages.length === 0 && (
          <div className="welcome">
            <h2>Welcome 👋</h2>
            <p>Ask me anything.</p>
          </div>
        )}

        {messages.map((msg, index) => (
          <div key={index}>
            <div className="user-message">
              <strong>You</strong>

              <button
                className="edit-btn"
                onClick={() => editMessage(index)}
              >
                Edit
              </button>

              <p>{msg.user}</p>
            </div>

            <div className="bot-message">
              <strong>AI</strong>
              <p>{msg.bot}</p>
            </div>
          </div>
        ))}
      </div>

      <div className="input-box">
        <input
          type="text"
          placeholder="Type your message..."
          value={input}
          onChange={(e) => setInput(e.target.value)}
          onKeyDown={(e) => {
            if (e.key === "Enter") {
              sendMessage();
            }
          }}
        />

        <button onClick={sendMessage} disabled={loading}>
          {loading ? "Sending..." : "Send"}
        </button>
      </div>
    </div>
  );
}

export default Chat;