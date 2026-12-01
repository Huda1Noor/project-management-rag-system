import { useState } from "react";
import { Plus, X, ArrowLeft, Mail, Pencil, UserX, UserCheck, Search } from "lucide-react";
import { api } from "../api";
import "./Collab.css";

type Member = { id: number; full_name: string; email?: string | null; role: string; is_active: boolean };
type Task = { id: number; project_id: number; title: string; assignee_id?: number; priority: string; status: string; due_date?: string };
type Project = { id: number; name: string };

const blank = { full_name: "", email: "", role: "member" };
const today = () => new Date().toISOString().slice(0, 10);

export default function TeamPage({ members, tasks, projects, onChanged, onError }: {
  members: Member[]; tasks: Task[]; projects: Project[]; onChanged: () => Promise<void> | void; onError: (m: string) => void;
}) {
  const [selectedId, setSelectedId] = useState<number | null>(null);
  const [modal, setModal] = useState(false);
  const [editing, setEditing] = useState<Member | null>(null);
  const [form, setForm] = useState<any>(blank);
  const [saving, setSaving] = useState(false);
  const [query, setQuery] = useState("");
  const [showInactive, setShowInactive] = useState(false);

  const statsFor = (id: number) => {
    const mine = tasks.filter(t => t.assignee_id === id);
    const completed = mine.filter(t => t.status === "completed").length;
    const overdue = mine.filter(t => t.status !== "completed" && t.due_date && t.due_date < today()).length;
    return { mine, completed, pending: mine.length - completed, overdue };
  };

  function openNew() { setEditing(null); setForm(blank); setModal(true); }
  function openEdit(m: Member) { setEditing(m); setForm({ full_name: m.full_name, email: m.email || "", role: m.role }); setModal(true); }

  async function save(e: React.FormEvent) {
    e.preventDefault();
    setSaving(true);
    try {
      const data = { full_name: form.full_name.trim(), email: form.email.trim() || null, role: form.role.trim() || "member" };
      if (editing) await api.updateMember(editing.id, data); else await api.createMember(data);
      setModal(false); setEditing(null); setForm(blank);
      await onChanged();
    } catch (err: any) { onError(err.message || "Could not save team member"); }
    finally { setSaving(false); }
  }

  async function toggleActive(m: Member) {
    if (m.is_active && !confirm(`Deactivate ${m.full_name}? They can no longer be assigned new tasks.`)) return;
    try { await api.updateMember(m.id, { is_active: !m.is_active }); await onChanged(); }
    catch (err: any) { onError(err.message || "Could not update member"); }
  }

  const selected = members.find(m => m.id === selectedId) || null;
  const visible = members.filter(m => (showInactive || m.is_active) && `${m.full_name} ${m.email || ""} ${m.role}`.toLowerCase().includes(query.toLowerCase()));

  const modalEl = modal && (
    <div className="modal-backdrop">
      <form className="modal" onSubmit={save}>
        <div className="modal-head"><div><h2>{editing ? "Edit team member" : "Add team member"}</h2><p>Name, contact email and role.</p></div><button type="button" className="icon-button" onClick={() => setModal(false)}><X /></button></div>
        <label>Full name<input required maxLength={120} value={form.full_name} onChange={e => setForm({ ...form, full_name: e.target.value })} /></label>
        <label>Email<input type="email" value={form.email} onChange={e => setForm({ ...form, email: e.target.value })} /></label>
        <label>Role<input maxLength={80} value={form.role} onChange={e => setForm({ ...form, role: e.target.value })} placeholder="e.g. developer, designer" /></label>
        <div className="modal-actions"><button type="button" className="secondary" onClick={() => setModal(false)}>Cancel</button><button className="primary" disabled={saving}>{saving ? "Saving…" : editing ? "Save changes" : "Add member"}</button></div>
      </form>
    </div>
  );

  if (selected) {
    const s = statsFor(selected.id);
    return (<>
      <button className="text-button back-button" onClick={() => setSelectedId(null)}><ArrowLeft size={15} /> Back to team</button>
      <div className="page-heading">
        <div className="profile-head">
          <div className="avatar big">{selected.full_name.slice(0, 1).toUpperCase()}</div>
          <div>
            <div className="eyebrow">MEMBER PROFILE</div>
            <h1>{selected.full_name} {!selected.is_active && <span className="status on_hold">inactive</span>}</h1>
            <p>{selected.role}{selected.email && <> · <Mail size={12} /> {selected.email}</>}</p>
          </div>
        </div>
        <div className="heading-actions">
          <button className="secondary" onClick={() => openEdit(selected)}><Pencil size={15} /> Edit</button>
          <button className="secondary" onClick={() => toggleActive(selected)}>{selected.is_active ? <><UserX size={15} /> Deactivate</> : <><UserCheck size={15} /> Reactivate</>}</button>
        </div>
      </div>
      <div className="stats-grid">
        {[["Assigned", s.mine.length], ["Pending", s.pending], ["Completed", s.completed], ["Overdue", s.overdue]].map(([l, v]) => (
          <div className="stat-card" key={l as string}><div className="stat-top"><span>{l}</span></div><strong>{v}</strong><small>From assigned tasks</small></div>
        ))}
      </div>
      <div className="panel">
        <div className="panel-heading"><div><h2>Assigned tasks</h2><p>Everything currently assigned to {selected.full_name}</p></div></div>
        <div className="table-wrap"><table><thead><tr><th>TASK</th><th>PROJECT</th><th>PRIORITY</th><th>STATUS</th><th>DUE DATE</th></tr></thead><tbody>
          {s.mine.map(t => <tr key={t.id}><td>{t.title}</td><td>{projects.find(p => p.id === t.project_id)?.name || "—"}</td><td><span className={`priority ${t.priority}`}>{t.priority}</span></td><td>{t.status.replace("_", " ")}</td><td>{t.due_date || "—"}</td></tr>)}
        </tbody></table>{!s.mine.length && <div className="empty">No tasks assigned.</div>}</div>
      </div>
      {modalEl}
    </>);
  }

  return (<>
    <div className="page-heading">
      <div><div className="eyebrow">COLLABORATION</div><h1>Team members</h1><p>Manage your team, view profiles and monitor workload.</p></div>
      <button className="primary" onClick={openNew}><Plus size={17} /> Add member</button>
    </div>
    <div className="panel">
      <div className="filter-toolbar">
        <div className="search"><Search size={17} /><input placeholder="Search name, email or role..." value={query} onChange={e => setQuery(e.target.value)} /></div>
        <label className="check"><input type="checkbox" checked={showInactive} onChange={e => setShowInactive(e.target.checked)} /> Show inactive</label>
      </div>
      <div className="team-grid">
        {visible.map(m => {
          const s = statsFor(m.id);
          return (
            <button className={`team-card${m.is_active ? "" : " inactive"}`} key={m.id} onClick={() => setSelectedId(m.id)}>
              <div className="avatar big">{m.full_name.slice(0, 1).toUpperCase()}</div>
              <div className="team-info">
                <b>{m.full_name}</b><small>{m.role}{!m.is_active && " · inactive"}</small>
                <div className="team-counts"><span>{s.pending} pending</span><span>{s.completed} done</span>{s.overdue > 0 && <span className="late">{s.overdue} overdue</span>}</div>
              </div>
            </button>
          );
        })}
      </div>
      {!visible.length && <div className="empty">{members.length ? "No members match your search." : "No team members yet. Add your first one."}</div>}
    </div>
    {modalEl}
  </>);
}
