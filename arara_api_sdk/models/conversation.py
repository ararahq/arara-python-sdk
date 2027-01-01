from typing import Optional
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field


class ConversationReplyRequest(BaseModel):
    """Reply inside an open conversation window.

    Send ``body``, ``media_url`` or both (the text becomes the caption).
    """

    model_config = ConfigDict(populate_by_name=True)

    conversation_id: UUID = Field(..., alias="conversationId")
    body: Optional[str] = None
    media_url: Optional[str] = Field(None, alias="mediaUrl")
