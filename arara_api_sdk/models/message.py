from datetime import datetime
from decimal import Decimal
from typing import Any, Dict, List, Optional

from pydantic import (
    AwareDatetime,
    BaseModel,
    ConfigDict,
    Field,
    field_validator,
    model_validator,
)

MAX_BATCH_SIZE = 1000
FORBIDDEN_VARIABLE_CHARS = ("\n", "\r", "\t")


def _check_variables(values: Optional[List[str]]) -> Optional[List[str]]:
    """Reject variables with newlines or tabs, which WhatsApp refuses."""
    if not values:
        return values
    for item in values:
        if any(char in item for char in FORBIDDEN_VARIABLE_CHARS):
            raise ValueError("Variables cannot contain newlines or tabs")
    return values


class LocationContent(BaseModel):
    """A location message."""

    latitude: float
    longitude: float
    name: Optional[str] = None
    address: Optional[str] = None


class ReactionContent(BaseModel):
    """An emoji reaction to an earlier message (``ara_msg_...``)."""

    model_config = ConfigDict(populate_by_name=True)

    emoji: str
    message_id: str = Field(..., alias="messageId")


class SendMessageRequest(BaseModel):
    """Request model for sending a message.

    Set exactly one of ``template_name``, ``body`` (or ``html``),
    ``interactive``, ``location`` or ``reaction``. ``channel`` is ``whatsapp``
    (default), ``sms`` or ``email``; SMS takes only ``body`` and e-mail takes
    ``body``/``html``, ``subject`` and ``reply_to_email``. Anything but a
    template needs an open 24h window on WhatsApp.

    ``media_url`` attaches media to a free-form message and needs ``body`` as
    the caption. ``scheduled_at`` only works with templates.
    """

    model_config = ConfigDict(populate_by_name=True)

    receiver: str
    sender: Optional[str] = None
    channel: Optional[str] = None
    template_name: Optional[str] = Field(None, alias="templateName")
    template_variables: Optional[List[str]] = Field(None, alias="variables")
    smart_link_param: Optional[str] = Field(None, alias="smartLinkParam")
    smart_link_url: Optional[str] = Field(None, alias="smartLinkUrl")
    body: Optional[str] = None
    subject: Optional[str] = None
    html: Optional[str] = None
    reply_to_email: Optional[str] = Field(None, alias="replyToEmail")
    type: Optional[str] = None
    interactive: Optional[Dict[str, Any]] = None
    charge: Optional[Dict[str, Any]] = None
    location: Optional[LocationContent] = None
    reaction: Optional[ReactionContent] = None
    reply_to: Optional[str] = Field(None, alias="replyTo")
    media_url: Optional[str] = Field(None, alias="media_url")
    scheduled_at: Optional[AwareDatetime] = Field(None, alias="scheduled_at")
    mode: Optional[str] = None

    @field_validator("template_variables")
    @classmethod
    def validate_variables(cls, value: Optional[List[str]]) -> Optional[List[str]]:
        """Reject variables with newlines or tabs."""
        return _check_variables(value)


class MessageTimes(BaseModel):
    """Instants of a message; each one is null until it happens."""

    model_config = ConfigDict(populate_by_name=True)

    created_at: Optional[datetime] = Field(None, alias="createdAt")
    sent_at: Optional[datetime] = Field(None, alias="sentAt")
    delivered_at: Optional[datetime] = Field(None, alias="deliveredAt")
    read_at: Optional[datetime] = Field(None, alias="readAt")
    failed_at: Optional[datetime] = Field(None, alias="failedAt")
    received_at: Optional[datetime] = Field(None, alias="receivedAt")


class MessageResponse(BaseModel):
    """A message as returned by ``POST /v1/messages`` and ``GET /v1/messages/{id}``.

    ``status`` is one of ``PENDING``, ``SCHEDULED``, ``PROCESSING``, ``SENT``,
    ``DELIVERED``, ``READ``, ``FAILED``, ``CANCELED``, ``WAITING_BALANCE`` or
    ``WAITING_LIMIT``. ``cost`` is null when it was not computed up front and
    ``times`` is null for queued or held messages.
    """

    model_config = ConfigDict(populate_by_name=True)

    id: Optional[str] = None
    status: str
    mode: str
    channel: Optional[str] = None
    sender: Optional[str] = None
    receiver: str
    body: Optional[str] = None
    cost: Optional[Decimal] = None
    reason: Optional[str] = None
    provider_error_code: Optional[str] = Field(None, alias="providerErrorCode")
    times: Optional[MessageTimes] = None


class BatchMessageItem(BaseModel):
    """One recipient of a batch send.

    ``sender`` is deprecated: a batch leaves from one number, set on
    ``BatchMessageRequest.sender``.
    """

    model_config = ConfigDict(populate_by_name=True)

    receiver: str
    variables: Optional[List[str]] = None
    sender: Optional[str] = Field(None, exclude=True)
    smart_link_param: Optional[str] = Field(None, alias="smartLinkParam")
    smart_link_url: Optional[str] = Field(None, alias="smartLinkUrl")
    media_url: Optional[str] = Field(None, alias="mediaUrl")

    @field_validator("variables")
    @classmethod
    def validate_variables(cls, value: Optional[List[str]]) -> Optional[List[str]]:
        """Reject variables with newlines or tabs."""
        return _check_variables(value)


class BatchMessageRequest(BaseModel):
    """``POST /v1/messages/batch``: same template to up to 1000 recipients."""

    model_config = ConfigDict(populate_by_name=True)

    template_name: str = Field(..., alias="templateName")
    sender: Optional[str] = None
    messages: List[BatchMessageItem] = Field(
        ..., min_length=1, max_length=MAX_BATCH_SIZE
    )

    @model_validator(mode="after")
    def lift_item_sender(self) -> "BatchMessageRequest":
        """Move a sender repeated on every item to the request, where it counts."""
        senders = {item.sender for item in self.messages}
        if senders == {None}:
            return self
        common = senders.pop() if len(senders) == 1 else None
        if common is None or self.sender not in (None, common):
            raise ValueError("A batch has one sender: set BatchMessageRequest.sender")
        self.sender = common
        return self


class BatchMessageItemResponse(BaseModel):
    """Per-recipient result of a batch; ``id`` and ``cost`` are null on failure."""

    id: Optional[str] = None
    receiver: str
    status: str
    cost: Optional[Decimal] = None


class BatchMessageResponse(BaseModel):
    """Result of a batch send."""

    model_config = ConfigDict(populate_by_name=True)

    batch_id: str = Field(..., alias="batchId")
    template_name: Optional[str] = Field(None, alias="templateName")
    total: int
    accepted: int
    total_cost: Optional[Decimal] = Field(None, alias="totalCost")
    messages: List[BatchMessageItemResponse] = []
