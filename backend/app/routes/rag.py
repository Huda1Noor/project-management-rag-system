
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import SessionLocal
from app.schemas.rag import RAGChatRequest, RAGChatResponse
from app.rag.answer import generate_answer

router = APIRouter(
    prefix="/rag",
    tags=["RAG Assistant"]
)


def get_db():
    db = SessionLocal()

    try:
        yield db
    finally:
        db.close()


@router.post("/chat", response_model=RAGChatResponse)
def chat_with_rag(
    request: RAGChatRequest,
    db: Session = Depends(get_db)
):
    try:
        result = generate_answer(
            db=db,
            question=request.question,
            project_id=request.project_id
        )

        if "error" in result:
            raise HTTPException(
                status_code=404,
                detail=result["error"]
            )

        return result

    except HTTPException:
        raise

    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"RAG processing failed: {str(e)}"
        )
