
const API_URL = "http://127.0.0.1:8000";

export async function sendRAGMessage(question, projectId) {
    const response = await fetch(`${API_URL}/rag/chat`, {
        method: "POST",
        headers: {
            "Content-Type": "application/json"
        },
        body: JSON.stringify({
            question: question,
            project_id: projectId
        })
    });

    if (!response.ok) {
        const error = await response.json();
        throw new Error(error.detail || "Something went wrong");
    }

    return await response.json();
}
