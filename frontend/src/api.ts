const API = import.meta.env.VITE_API_URL || "http://localhost:8000/api";
async function request<T>(path: string, options: RequestInit = {}): Promise<T> {
  const response = await fetch(`${API}${path}`, { ...options, headers: { "Content-Type": "application/json", ...(options.headers || {}) } });
  if (!response.ok) {
    const body = await response.json().catch(() => ({}));
    const detail = Array.isArray(body.detail) ? body.detail.map((x:any)=>`${(x.loc||[]).join(".")}: ${x.msg}`).join("; ") : (body.detail || `Request failed (${response.status})`);
    throw new Error(String(detail));
  }
  if (response.status === 204) return undefined as T;
  return response.json();
}
export const api = {
  summary: () => request<any>("/dashboard/summary"),
  projects: (query="") => request<any[]>(`/projects${query || "?page_size=100"}`),
  project: (id:number) => request<any>(`/projects/${id}`),
  tasks: (query="") => request<any[]>(`/tasks${query || "?page_size=100"}`),
  task: (id:number) => request<any>(`/tasks/${id}`),
  members: () => request<any[]>("/team-members"),
  allMembers: () => request<any[]>("/team-members?active_only=false"),
  updateMember: (id:number,data:any) => request<any>(`/team-members/${id}`,{method:"PATCH",body:JSON.stringify(data)}),
  comments: (taskId:number) => request<any[]>(`/tasks/${taskId}/comments`),
  addComment: (taskId:number,data:any) => request<any>(`/tasks/${taskId}/comments`,{method:"POST",body:JSON.stringify(data)}),
  deleteComment: (id:number) => request<any>(`/tasks/comments/${id}`,{method:"DELETE"}),
  createMember: (data:any) => request<any>("/team-members",{method:"POST",body:JSON.stringify(data)}),
  createProject: (data:any) => request<any>("/projects", {method:"POST",body:JSON.stringify(data)}),
  updateProject: (id:number,data:any) => request<any>(`/projects/${id}`,{method:"PATCH",body:JSON.stringify(data)}),
  archiveProject: (id:number) => request<any>(`/projects/${id}/archive`,{method:"POST"}),
  restoreProject: (id:number) => request<any>(`/projects/${id}/restore`,{method:"POST"}),
  deleteProject: (id:number) => request<void>(`/projects/${id}`,{method:"DELETE"}),
  createTask: (data:any) => request<any>("/tasks",{method:"POST",body:JSON.stringify(data)}),
  updateTask: (id:number,data:any) => request<any>(`/tasks/${id}`,{method:"PATCH",body:JSON.stringify(data)}),
  activities: (limit=50) => request<any[]>(`/activities/recent?limit=${limit}`),
  chat: (question:string, projectId:number) => request<{question:string;answer:string;sources:any[]}>("/rag/chat",{method:"POST",body:JSON.stringify({question,project_id:projectId})}),
  deleteTask: (id:number) => request<void>(`/tasks/${id}`,{method:"DELETE"})
};
