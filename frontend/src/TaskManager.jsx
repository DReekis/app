import React, { useEffect, useState } from "react";

const API = import.meta.env.VITE_API_URL || "";

export default function TaskManager() {
  const [tasks, setTasks] = useState([]);
  const [form, setForm] = useState({ title: "", description: "" });
  const [editing, setEditing] = useState(null);

  useEffect(() => { fetchTasks(); }, []);

  async function fetchTasks() {
    try {
      const res = await fetch(`${API}/api/tasks`);
      if (!res.ok) {
        const txt = await res.text().catch(()=>null);
        console.error("fetchTasks error", res.status, txt);
        setTasks([]);
        return;
      }
      const data = await res.json();
      setTasks(Array.isArray(data) ? data : []);
    } catch (err) {
      console.error("fetchTasks exception", err);
      setTasks([]);
    }
  }

  async function submit(e) {
    e.preventDefault();
    const url = editing ? `${API}/api/tasks/${editing}` : `${API}/api/tasks`;
    const method = editing ? "PUT" : "POST";
    try {
      const res = await fetch(url, {
        method,
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(form),
      });
      if (!res.ok) {
        const text = await res.text().catch(()=>null);
        console.error("submit failed", res.status, text);
        alert(text || `Request failed ${res.status}`);
        return;
      }
      const text = await res.text();
      const created = text ? JSON.parse(text) : null;
      setForm({ title: "", description: "" });
      setEditing(null);
      fetchTasks();
    } catch (err) {
      console.error("submit exception", err);
      alert("Network error");
    }
  }

  function startEdit(t) {
    setEditing(t.id);
    setForm({ title: t.title || "", description: t.description || "" });
  }

  async function removeTask(id) {
    if (!window.confirm("Delete task?")) return;
    try {
      const res = await fetch(`${API}/api/tasks/${id}`, { method: "DELETE" });
      if (!res.ok) {
        const txt = await res.text().catch(()=>null);
        console.error("delete failed", res.status, txt);
        alert(txt || `Delete failed ${res.status}`);
        return;
      }
      fetchTasks();
    } catch (err) {
      console.error("delete exception", err);
      alert("Network error");
    }
  }

  return (
    <div style={{ padding: 12 }}>
      <form onSubmit={submit} style={{ marginBottom: 12 }}>
        <input required placeholder="title" value={form.title} onChange={e=>setForm({...form, title: e.target.value})} />
        <input placeholder="description" value={form.description} onChange={e=>setForm({...form, description: e.target.value})} />
        <button type="submit">{editing ? "Update" : "Create"}</button>
        {editing && <button type="button" onClick={()=>{setEditing(null); setForm({title:"",description:""})}}>Cancel</button>}
      </form>

      <ul>
        {tasks.map(t => (
          <li key={t.id}>
            <strong>{t.title}</strong> <small>{t.description}</small>
            <button onClick={()=>startEdit(t)}>Edit</button>
            <button onClick={()=>removeTask(t.id)}>Delete</button>
          </li>
        ))}
      </ul>
    </div>
  );
}
