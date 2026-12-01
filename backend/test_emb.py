
from app.database import SessionLocal
from app.rag.answer import generate_answer

db = SessionLocal()

try:
    result = generate_answer(
        db=db,
        question="What tasks are related to login problems?",
        project_id=2
    )

    print("\nAI GENERATED ANSWER:")
    print(result.get("answer", result.get("error")))

    print("\nSOURCE REFERENCES:")

    for source in result.get("sources", []):
        print(source)

finally:
    db.close()
