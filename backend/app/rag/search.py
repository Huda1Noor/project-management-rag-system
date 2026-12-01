
from app.rag.embeddings import generate_embedding
from app.rag.vectorstore import search_similar


def semantic_search(
    db,
    question,
    project_id=None,
    task_id=None,
    record_type=None,
    limit=5
):
    # Convert the user's question into a vector
    query_embedding = generate_embedding(question)

    # Search for similar records in pgvector
    results = search_similar(
        db=db,
        query_embedding=query_embedding,
        limit=limit,
        record_type=record_type,
        project_id=project_id,
        task_id=task_id
    )

    return results
