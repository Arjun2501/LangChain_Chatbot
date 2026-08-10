import axios from "axios";

const API = "http://127.0.0.1:8000";

function Sidebar({
  sessions,
  createNewChat,
  openSession,
  currentSession,
  refreshSidebar,
}) {
  const deleteChat = async (id) => {
    try {
      await axios.delete(`${API}/session/${id}`);

      if (refreshSidebar) {
        refreshSidebar();
      }
    } catch (err) {
      console.log(err);
    }
  };

  return (
    <div className="sidebar">
      <div className="sidebar-header">
        <h2>🤖 ChatBot</h2>

        <button className="new-chat-btn" onClick={createNewChat}>
          + New Chat
        </button>
      </div>

      <div className="chat-list">
        {Object.keys(sessions).length === 0 && (
          <p className="empty-chat">No Chats</p>
        )}

        {Object.entries(sessions).map(([id, chat]) => (
          <div
            key={id}
            className={
              currentSession === id
                ? "chat-item active"
                : "chat-item"
            }
          >
            <div
              className="chat-title"
              onClick={() => openSession(id)}
            >
              {chat.title}
            </div>

            <button
              className="delete-btn"
              onClick={() => deleteChat(id)}
            >
              ❌
            </button>
          </div>
        ))}
      </div>
    </div>
  );
}

export default Sidebar;