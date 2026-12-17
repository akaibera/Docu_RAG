
from fastapi import APIRouter, HTTPException, Depends
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from backend.database import get_db
from backend.models import ChatConversation, ChatMessage
from backend.services.rag_service import generate_answer

router = APIRouter(
    prefix="/chat",
    tags=["Chat"]
)


class ChatRequest(BaseModel):
    question: str = Field(min_length=2, max_length=2000)
    k: int = Field(default=4, ge=1, le=10)
    conversation_id: str | None = None


@router.post("/ask")
def ask_question(
    request: ChatRequest,
    db: Session = Depends(get_db)
):

    try:
        # Step 1: Find or create a conversation
        if request.conversation_id:
            conversation = db.query(ChatConversation).filter(
                ChatConversation.id == request.conversation_id
            ).first()

            if not conversation:
                raise HTTPException(
                    status_code=404,
                    detail="Conversation not found"
                )

        else:
            conversation = ChatConversation(
                title=request.question[:80]
            )

            db.add(conversation)
            db.commit()
            db.refresh(conversation)

        # Step 2: Save the user's question
        user_message = ChatMessage(
            conversation_id=conversation.id,
            role="user",
            content=request.question
        )

        db.add(user_message)
        db.commit()

        # Step 3: Generate the RAG answer
        result = generate_answer(
            question=request.question,
            k=request.k
        )

        # Step 4: Save the AI response
        assistant_message = ChatMessage(
            conversation_id=conversation.id,
            role="assistant",
            content=result["answer"],
            sources=result["sources"]
        )

        db.add(assistant_message)
        db.commit()

        # Step 5: Return the result
        return {
            "status": "success",
            "conversation_id": conversation.id,
            "question": request.question,
            "answer": result["answer"],
            "sources": result["sources"]
        }

    except HTTPException:
        raise

    except Exception as error:
        db.rollback()

        raise HTTPException(
            status_code=500,
            detail=f"Unable to process chat: {str(error)}"
        )


@router.get("/history/{conversation_id}")
def get_chat_history(
    conversation_id: str,
    db: Session = Depends(get_db)
):

    conversation = db.query(ChatConversation).filter(
        ChatConversation.id == conversation_id
    ).first()

    if not conversation:
        raise HTTPException(
            status_code=404,
            detail="Conversation not found"
        )

    messages = db.query(ChatMessage).filter(
        ChatMessage.conversation_id == conversation_id
    ).order_by(
        ChatMessage.created_at.asc()
    ).all()

    return {
        "conversation_id": conversation.id,
        "title": conversation.title,
        "messages": [
            {
                "role": message.role,
                "content": message.content,
                "sources": message.sources,
                "created_at": message.created_at
            }
            for message in messages
        ]
    }
