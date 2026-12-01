
import os

from groq import Groq
from dotenv import load_dotenv

from app.rag.retrieval import hybrid_retrieval

load_dotenv()

client = Groq(
    api_key=os.getenv("GROQ_API_KEY")
)

MODEL_NAME = os.getenv(
    "GROQ_MODEL",
    "openai/gpt-oss-120b"
)


def generate_answer(db, question, project_id):

    # Step 1: Retrieve relevant database information
    retrieved_data = hybrid_retrieval(
        db=db,
        question=question,
        project_id=project_id
    )

    if "error" in retrieved_data:
        return retrieved_data

    sources = []

    # Step 2: Add project as a source
    project = retrieved_data["project"]

    sources.append({
        "source_id": f"PROJECT-{project['id']}",
        "record_type": "project",
        "record_id": project["id"],
        "content": project["name"]
    })

    # Step 3: Add SQL task records as sources
    for task in retrieved_data["tasks"]:
        sources.append({
            "source_id": f"TASK-{task['task_id']}",
            "record_type": "task",
            "record_id": task["task_id"],
            "content": task["title"]
        })

    # Step 4: Add semantic search records as sources
    for record in retrieved_data["semantic_results"]:
        source_id = (
            f"{record['record_type'].upper()}-"
            f"{record['record_id']}"
        )

        if not any(s["source_id"] == source_id for s in sources):
            sources.append({
                "source_id": source_id,
                "record_type": record["record_type"],
                "record_id": record["record_id"],
                "content": record["content"]
            })

    # Step 5: Prepare context for the LLM
    context = {
        "project": retrieved_data["project"],
        "task_counts": retrieved_data["task_counts"],
        "tasks": retrieved_data["tasks"],
        "semantic_results": retrieved_data["semantic_results"]
    }

    prompt = f"""
You are an AI assistant for a Project Management System.

Answer the user's question using ONLY the provided database context.

Rules:
1. Do not invent project or task information.
2. Use exact SQL data for task counts, statuses and deadlines.
3. Use semantic results for descriptions, comments and activities.
4. If information is missing, clearly say so.
5. Mention relevant source IDs in your answer.
6. Keep the answer clear and concise.

Database Context:
{context}

Available Source IDs:
{sources}

User Question:
{question}

Generate the answer with relevant source IDs.
"""

    # Step 6: Generate answer using Groq
    response = client.chat.completions.create(
        model=MODEL_NAME,
        messages=[
            {
                "role": "system",
                "content": "You answer project management questions using retrieved database context."
            },
            {
                "role": "user",
                "content": prompt
            }
        ],
        temperature=0.2
    )

    answer = response.choices[0].message.content

    # Step 7: Return answer and source references
    return {
        "question": question,
        "answer": answer,
        "sources": sources
    }
