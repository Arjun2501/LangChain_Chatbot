import { useEffect, useState } from "react";
import axios from "axios";
import Sidebar from "./Sidebar";
import Chat from "./Chat";
import "./App.css";

const API = "http://127.0.0.1:8000";

function App() {
  const [sessions, setSessions] = useState({});
  const [currentSession, setCurrentSession] = useState("");
  const [messages, setMessages] = useState([]);

  useEffect(() => {
    initializeChat();
  }, []);

  // ----------------------------
  // Create first chat on startup
  // ----------------------------
  const initializeChat = async () => {
    try {
      const res = await axios.post(`${API}/new`);

      setCurrentSession(res.data.session);

      await loadSessions();

      setMessages([]);
    } catch (err) {
      console.error(err);
    }
  };

  // ----------------------------
  // Load sidebar sessions
  // ----------------------------
  const loadSessions = async () => {
    try {
      const res = await axios.get(`${API}/sessions`);

      setSessions(res.data);
    } catch (err) {
      console.error(err);
    }
  };

  // ----------------------------
  // New Chat Button
  // ----------------------------
  const createNewChat = async () => {
    try {
      const res = await axios.post(`${API}/new`);

      setCurrentSession(res.data.session);

      setMessages([]);

      await loadSessions();
    } catch (err) {
      console.error(err);
    }
  };

  // ----------------------------
  // Open Previous Chat
  // ----------------------------
  const openSession = async (sessionId) => {
    try {
      setCurrentSession(sessionId);

      const res = await axios.get(
        `${API}/messages/${sessionId}`
      );

      const history = [];

      for (let i = 0; i < res.data.length; i += 2) {
        history.push({
          user: res.data[i][1],
          bot: res.data[i + 1] ? res.data[i + 1][1] : "",
        });
      }

      setMessages(history);
    } catch (err) {
      console.error(err);
    }
  };

  return (
    <div className="container">
      <Sidebar
        sessions={sessions}
        currentSession={currentSession}
        createNewChat={createNewChat}
        openSession={openSession}
        refreshSidebar={loadSessions}
      />

      <Chat
        session={currentSession}
        messages={messages}
        setMessages={setMessages}
        refreshSidebar={loadSessions}
      />
    </div>
  );
}

export default App;