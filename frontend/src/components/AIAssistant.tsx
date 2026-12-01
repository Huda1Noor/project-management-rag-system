import { useEffect, useRef, useState } from "react";
import { Sparkles, Send, Bot, User as UserIcon } from "lucide-react";
import { api } from "../api";
import "./AIAssistant.css";

type ProjectLite = { id: number; name: string };
type Source = { source_id: string; record_type?: string; record_id?: number; content: string };
type Message = { role: "user" | "assistant"; content: string; sources?: Source[]; error?: boolean };

const SUGGESTIONS = [
  "What tasks are related to login problems?",
  "Show me high priority tasks",
  "Summarize this project's status",
];

export default function AIAssistant({ active }: { active: boolean }) {
  const [projects, setProjects] = useState<ProjectLite[]>([]);
  const [loadError, setLoadError] = useState("");
  const [projectId, setProjectId] = useState<string>("");
  const [question, setQuestion] = useState("");
  const [messages, setMessages] = useState<Message[]>([]);
  const [loading, setLoading] = useState(false);
  const endRef = useRef<HTMLDivElement>(null);

  // Load the live (non-archived) project list each time the tab is opened.
  useEffect(() => {
    if (!active) return;
    api.projects().then(p => { setProjects(p); setLoadError(""); }).catch(e => setLoadError(e.message || "Could not load projects"));
  }, [active]);

  // Default to the first available project and recover if the selected one disappears.
  useEffect(() => {
    if (!projects.length) { setProjectId(""); return; }
    if (!projects.some(p => String(p.id) === projectId)) setProjectId(String(projects[0].id));
  }, [projects, projectId]);

  useEffect(() => { endRef.current?.scrollIntoView({ behavior: "smooth" }); }, [messages, loading]);

  async function send(text = question) {
    const q = text.trim();
    if (!q || loading || !projectId) return;
    setMessages(prev => [...prev, { role: "user", content: q }]);
    setQuestion("");
    setLoading(true);
    try {
      const data = await api.chat(q, Number(projectId));
      setMessages(prev => [...prev, { role: "assistant", content: data.answer, sources: data.sources }]);
    } catch (e: any) {
      setMessages(prev => [...prev, { role: "assistant", content: e.message || "Request failed", error: true }]);
    } finally {
      setLoading(false);
    }
  }

  const project = projects.find(p => String(p.id) === projectId);

  return (
    <div className="ai-wrap">
      <div className="ai-toolbar">
        <label>
          Project context
          <select value={projectId} onChange={e => setProjectId(e.target.value)} disabled={!projects.length}>
            {!projects.length && <option value="">No projects available</option>}
            {projects.map(p => <option key={p.id} value={p.id}>{p.name}</option>)}
          </select>
        </label>
        {messages.length > 0 && <button className="secondary" onClick={() => setMessages([])}>Clear chat</button>}
      </div>

      {loadError && <div className="error-banner">{loadError}</div>}
      <div className="ai-chat panel">
        {messages.length === 0 && !loading && (
          <div className="ai-welcome">
            <div className="ai-welcome-icon"><Sparkles size={22} /></div>
            <h2>How can I help you?</h2>
            <p>Ask about tasks, assignments, comments and activity{project ? <> in <b>{project.name}</b></> : null}.</p>
            <div className="ai-suggestions">
              {SUGGESTIONS.map(s => (
                <button key={s} disabled={!projectId} onClick={() => send(s)}>{s}</button>
              ))}
            </div>
          </div>
        )}

        {messages.map((m, i) => (
          <div key={i} className={`ai-message ${m.role}${m.error ? " error" : ""}`}>
            <div className="ai-label">
              {m.role === "user" ? <UserIcon size={13} /> : <Bot size={13} />}
              {m.role === "user" ? "You" : "AI Assistant"}
            </div>
            <div className="ai-content">{m.content}</div>
            {!!m.sources?.length && (
              <div className="ai-sources">
                <strong>Sources used</strong>
                {m.sources.map((s, j) => (
                  <div className="ai-source" key={`${s.source_id}-${j}`}>
                    <span>{s.source_id}</span>{s.content}
                  </div>
                ))}
              </div>
            )}
          </div>
        ))}

        {loading && <div className="ai-message assistant"><div className="ai-content ai-thinking">AI is thinking…</div></div>}
        <div ref={endRef} />
      </div>

      <form className="ai-input" onSubmit={e => { e.preventDefault(); send(); }}>
        <input
          value={question}
          onChange={e => setQuestion(e.target.value)}
          placeholder={projectId ? "Ask anything about your project..." : "Create a project first to use the assistant"}
          disabled={!projectId}
        />
        <button className="primary" type="submit" disabled={loading || !question.trim() || !projectId}>
          <Send size={15} /> Send
        </button>
      </form>
      <p className="ai-note">Powered by BGE-M3, PostgreSQL pgvector and Groq</p>
    </div>
  );
}
