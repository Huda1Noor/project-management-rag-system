import { useEffect, useState } from "react";
import { MessageSquare, Send, Trash2 } from "lucide-react";
import { api } from "../api";
import "./Collab.css";

type Member = { id: number; full_name: string };

export default function TaskComments({ taskId, members }: { taskId: number; members: Member[] }) {
  const [comments, setComments] = useState<any[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [authorId, setAuthorId] = useState("");
  const [text, setText] = useState("");
  const [posting, setPosting] = useState(false);

  async function load() {
    setLoading(true);
    try { setComments(await api.comments(taskId)); setError(""); }
    catch (e: any) { setError(e.message || "Could not load comments"); }
    finally { setLoading(false); }
  }
  useEffect(() => { load(); }, [taskId]);
  useEffect(() => { if (!authorId && members.length) setAuthorId(String(members[0].id)); }, [members, authorId]);

  async function post(e: React.FormEvent) {
    e.preventDefault();
    const author = members.find(m => String(m.id) === authorId);
    if (!author || !text.trim() || posting) return;
    setPosting(true);
    try {
      await api.addComment(taskId, { user_id: author.id, user_name: author.full_name, content: text.trim() });
      setText("");
      await load();
    } catch (err: any) { setError(err.message || "Could not post comment"); }
    finally { setPosting(false); }
  }
  async function remove(id: number) {
    if (!confirm("Delete this comment?")) return;
    try { await api.deleteComment(id); await load(); }
    catch (err: any) { setError(err.message || "Could not delete comment"); }
  }

  return (
    <section className="comments">
      <h3><MessageSquare size={15} /> Discussion <span>{comments.length}</span></h3>
      {error && <div className="inline-error">{error}</div>}
      {loading ? <div className="empty">Loading comments…</div> : (
        <div className="comment-list">
          {comments.map(c => (
            <div className="comment" key={c.id}>
              <div className="avatar">{c.user_name.slice(0, 1).toUpperCase()}</div>
              <div className="comment-body">
                <div className="comment-meta"><b>{c.user_name}</b><time>{new Date(c.created_at).toLocaleString()}</time></div>
                <p>{c.content}</p>
              </div>
              <button className="row-action" title="Delete comment" onClick={() => remove(c.id)}><Trash2 size={14} /></button>
            </div>
          ))}
          {!comments.length && <div className="empty">No comments yet. Start the discussion.</div>}
        </div>
      )}
      <form className="comment-form" onSubmit={post}>
        <select value={authorId} onChange={e => setAuthorId(e.target.value)} disabled={!members.length} aria-label="Comment as">
          {!members.length && <option value="">Add a team member first</option>}
          {members.map(m => <option key={m.id} value={m.id}>{m.full_name}</option>)}
        </select>
        <input value={text} onChange={e => setText(e.target.value)} placeholder="Write a comment…" disabled={!members.length} />
        <button className="primary" type="submit" disabled={posting || !text.trim() || !authorId}><Send size={14} /></button>
      </form>
    </section>
  );
}
