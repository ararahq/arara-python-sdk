from datetime import datetime
from decimal import Decimal
from typing import List, Optional

from pydantic import BaseModel, ConfigDict, Field, field_serializer


class WalletTransactionDTO(BaseModel):
    """A single wallet ledger entry."""

    model_config = ConfigDict(populate_by_name=True)

    id: str
    amount: Decimal
    type: str
    description: Optional[str] = None
    reference_id: Optional[str] = Field(None, alias="referenceId")
    mode: str
    created_at: Optional[datetime] = Field(None, alias="createdAt")
    has_receipt: bool = Field(False, alias="hasReceipt")
    fx_rate: Optional[Decimal] = Field(None, alias="fxRate")
    fx_quote_rate: Optional[Decimal] = Field(None, alias="fxQuoteRate")
    fx_quoted_at: Optional[datetime] = Field(None, alias="fxQuotedAt")
    fx_iof_rate: Optional[Decimal] = Field(None, alias="fxIofRate")


class WalletTransactionPageDTO(BaseModel):
    """Paginated wallet transactions."""

    model_config = ConfigDict(populate_by_name=True)

    content: List[WalletTransactionDTO]
    page: int
    size: int
    total_elements: int = Field(..., alias="totalElements")
    total_pages: int = Field(..., alias="totalPages")


class AutoRechargeSettingsDTO(BaseModel):
    """Auto-recharge configuration for the organization's wallet."""

    model_config = ConfigDict(populate_by_name=True)

    enabled: bool
    threshold: Decimal
    amount: Decimal
    last_attempt_at: Optional[datetime] = Field(None, alias="lastAttemptAt")
    last_failure_reason: Optional[str] = Field(None, alias="lastFailureReason")


class UpdateAutoRechargeRequest(BaseModel):
    """Request to update auto-recharge settings."""

    enabled: Optional[bool] = None
    threshold: Optional[Decimal] = None
    amount: Optional[Decimal] = None

    @field_serializer("threshold", "amount", when_used="json-unless-none")
    def serialize_money(self, value: Decimal) -> float:
        """Send money as a JSON number, as the API does."""
        return float(value)
