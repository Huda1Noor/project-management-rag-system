
import React, { useState } from "react";
import { sendRAGMessage } from "../services/ragApi";

function RAGChat() {

    const [question, setQuestion] = useState("");
    const [messages, setMessages] = useState([]);
    const [loading, setLoading] = useState(false);

    // Temporary project ID for testing
    const projectId = 2;

    const handleSend = async () => {

        if (!question.trim() || loading) {
            return;
        }

        const userQuestion = question;

        setMessages(prev => [
            ...prev,
            {
                role: "user",
                content: userQuestion
            }
        ]);

        setQuestion("");
        setLoading(true);

        try {

            const result = await sendRAGMessage(
                userQuestion,
                projectId
            );

            setMessages(prev => [
                ...prev,
                {
                    role: "assistant",
                    content: result.answer,
                    sources: result.sources
                }
            ]);

        } catch (error) {

            setMessages(prev => [
                ...prev,
                {
                    role: "assistant",
                    content: error.message,
                    sources: []
                }
            ]);

        } finally {
            setLoading(false);
        }
    };

    return (
        <div style={{ maxWidth: "750px", margin: "30px auto" }}>

            <h2>AI Project Assistant</h2>

            <div style={{
                border: "1px solid #ccc",
                padding: "15px",
                minHeight: "350px",
                borderRadius: "8px"
            }}>

                {messages.map((message, index) => (

                    <div key={index} style={{ marginBottom: "20px" }}>

                        <strong>
                            {message.role === "user" ? "You" : "AI Assistant"}
                        </strong>

                        <p>{message.content}</p>

                        {message.sources && message.sources.length > 0 && (
                            <div>
                                <strong>Sources:</strong>

                                {message.sources.map((source, i) => (
                                    <div key={i}>
                                        <small>
                                            {source.source_id} - {source.content}
                                        </small>
                                    </div>
                                ))}

                            </div>
                        )}

                    </div>

                ))}

                {loading && <p>AI is thinking...</p>}

            </div>

            <div style={{
                display: "flex",
                gap: "10px",
                marginTop: "15px"
            }}>

                <input
                    style={{ flex: 1, padding: "12px" }}
                    value={question}
                    onChange={(e) => setQuestion(e.target.value)}
                    onKeyDown={(e) => {
                        if (e.key === "Enter") handleSend();
                    }}
                    placeholder="Ask about your project..."
                />

                <button
                    onClick={handleSend}
                    disabled={loading || !question.trim()}
                >
                    Send
                </button>

            </div>

        </div>
    );
}

export default RAGChat;
