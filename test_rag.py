from app.services.rag import answer_question
from app.services.vector_store import load_vector_store

index, metadata = load_vector_store()

while True:
    question = input("\nQuestion (or q to quit): ").strip()
    if question.lower() == "q":
        break
    if question:
        answer, _ = answer_question(question, index, metadata)
        print("\n" + answer)