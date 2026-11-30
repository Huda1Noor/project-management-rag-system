
import { useState } from "react";
import "./App.css";

function App() {
  const [activePage, setActivePage] = useState("AI Assistant");
  const [question, setQuestion] = useState("");
  const [messages, setMessages] = useState([]);
  const [loading, setLoading] = useState(false);

  const projectId = 2;

  const navigation = [
    "AI Assistant",
    "Projects",
    "Tasks",
    "Team Members",
    "Activity History"
  ];

  const sendMessage = async () => {
    if (!question.trim() || loading) return;

    const userQuestion = question;

    setMessages(prev => [
      ...prev,
      { role: "user", content: userQuestion }
    ]);

    setQuestion("");
    setLoading(true);

    try {
      const response = await fetch("http://127.0.0.1:8000/rag/chat", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          question: userQuestion,
          project_id: projectId
        })
      });

      const data = await response.json();

      if (!response.ok) {
        throw new Error(data.detail || "Request failed");
      }

      setMessages(prev => [
        ...prev,
        {
          role: "assistant",
          content: data.answer,
          sources: data.sources
        }
      ]);

    } catch (error) {
      setMessages(prev => [
        ...prev,
        {
          role: "assistant",
          content: "Error: " + error.message
        }
      ]);
    } finally {
      setLoading(false);
    }
  };

  const renderPage = () => {
    if (activePage === "AI Assistant") {
      return (
        <>
          <div className="welcome">
            <div className="welcome-icon">✦</div>
            <h1>How can I help you?</h1>
            <p>
              Ask questions about tasks, projects, assignments,
              comments and project activities.
            </p>

            <div className="suggestions">
              {[
                "What tasks are related to login problems?",
                "Show me high priority tasks",
                "Summarize my project status"
              ].map((item, index) => (
                <button key={index} onClick={() => setQuestion(item)}>
                  {item}
                </button>
              ))}
            </div>
          </div>

          <div className="messages">
            {messages.map((message, index) => (
              <div key={index} className={`message ${message.role}`}>
                <div className="message-label">
                  {message.role === "user" ? "You" : "AI Assistant"}
                </div>

                <div className="message-content">
                  {message.content}
                </div>

                {message.sources?.length > 0 && (
                  <div className="sources">
                    <strong>Sources used</strong>

                    {message.sources.map((source, i) => (
                      <div className="source-item" key={i}>
                        <span>{source.source_id}</span>
                        {source.content}
                      </div>
                    ))}
                  </div>
                )}
              </div>
            ))}

            {loading && (
              <div className="message assistant">
                AI is thinking...
              </div>
            )}
          </div>

          <div className="input-container">
            <div className="input-box">
              <input
                value={question}
                onChange={e => setQuestion(e.target.value)}
                onKeyDown={e => {
                  if (e.key === "Enter") sendMessage();
                }}
                placeholder="Ask anything about your project..."
              />

              <button
                className="send-button"
                onClick={sendMessage}
                disabled={loading || !question.trim()}
              >
                Send ↑
              </button>
            </div>

            <p className="input-note">
              Powered by BGE-M3, PostgreSQL pgvector and Groq
            </p>
          </div>
        </>
      );
    }

    return (
      <div className="page-placeholder">
        <div className="welcome-icon">✦</div>
        <h1>{activePage}</h1>
        <p>
          The {activePage.toLowerCase()} section will be connected
          to the Project Management API.
        </p>
        <button onClick={() => setActivePage("AI Assistant")}>
          Open AI Assistant
        </button>
      </div>
    );
  };

  return (
    <div className="app">
      <aside className="sidebar">
        <h2>ProjectHub</h2>

        <p className="sidebar-label">WORKSPACE</p>

        {navigation.map(item => (
          <button
            key={item}
            className={`nav-item ${activePage === item ? "active" : ""}`}
            onClick={() => setActivePage(item)}
          >
            {item}
          </button>
        ))}

        <div className="sidebar-bottom">
          <span>Project Management System</span>
          <small>AI-powered workspace</small>
        </div>
      </aside>

      <main className="main-content">
        <header className="topbar">
          <div>
            <h3>{activePage}</h3>
            <p>
              {activePage === "AI Assistant"
                ? "Ask questions about your project data"
                : `Manage your ${activePage.toLowerCase()}`}
            </p>
          </div>

          <span className="status">
            <span className="status-dot"></span>
            AI Online
          </span>
        </header>

        <section className="chat-area">
          {renderPage()}
        </section>
      </main>
    </div>
  );
}

export default App;
