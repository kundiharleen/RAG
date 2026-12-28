
from fastapi import APIRouter, HTTPException, Request

from app.schemas.chat import ChatRequest, ChatResponse
from app.services.rag import answer_question

router = APIRouter(
    prefix="/chat",
    tags=["Chat"]
)


@router.post("/", response_model=ChatResponse)
def chat(request: ChatRequest, app_request: Request):

    index = app_request.app.state.vector_index
    metadata = app_request.app.state.metadata

    try:
        answer, passages = answer_question(
            request.question,
            index,
            metadata,
            document_id=request.document_id
        )

        # Only expose user-relevant source information
        clean_sources = []

        for passage in passages:
            clean_sources.append({
                "text": passage["text"],
                "page_number": passage["page_number"]
            })

        return ChatResponse(
            answer=answer,
            sources=clean_sources
        )

    except Exception as error:
        print(f"Chat error: {error}")

        raise HTTPException(
            status_code=500,
            detail="An error occurred while processing your question."
        )
