from datetime import datetime
from typing import List, Optional

from pydantic import BaseModel, ConfigDict, Field


class NumberCardDTO(BaseModel):
    """Detailed card for a single phone number, including health metrics."""

    model_config = ConfigDict(populate_by_name=True)

    id: str
    name: str
    alias: Optional[str] = None
    description: Optional[str] = None
    phone_number: str = Field(..., alias="phoneNumber")
    type: str
    is_default: bool = Field(..., alias="isDefault")
    status: str
    quality_score: str = Field(..., alias="qualityScore")
    messaging_tier: str = Field(..., alias="messagingTier")
    verified_at: Optional[datetime] = Field(None, alias="verifiedAt")
    last_health_check_at: Optional[datetime] = Field(None, alias="lastHealthCheckAt")
    provider: str
    created_at: Optional[datetime] = Field(None, alias="createdAt")
    messages_last_7d: int = Field(..., alias="messagesLast7d")
    messages_last_30d: int = Field(..., alias="messagesLast30d")
    delivered_last_30d: int = Field(0, alias="deliveredLast30d")
    provisioned_by_arara: bool = Field(False, alias="provisionedByArara")
    waba_id: Optional[str] = Field(None, alias="wabaId")
    is_coexistence: Optional[bool] = Field(None, alias="isCoexistence")
    paid_through_at: Optional[datetime] = Field(None, alias="paidThroughAt")


class NumbersSlotDTO(BaseModel):
    """Plan slot info for dedicated numbers."""

    model_config = ConfigDict(populate_by_name=True)

    used: int
    max: int
    included: int = 0
    plan_label: str = Field(..., alias="planLabel")
    at_cap: bool = Field(..., alias="atCap")
    no_entitlement: bool = Field(..., alias="noEntitlement")
    monthly_price_cents: int = Field(..., alias="monthlyPriceCents")
    monthly_total_cents: int = Field(..., alias="monthlyTotalCents")


class NumbersResponseDTO(BaseModel):
    """Numbers list with plan slot info."""

    numbers: List[NumberCardDTO]
    slot: NumbersSlotDTO


class RequestNumberRequest(BaseModel):
    """Request a new dedicated number."""

    model_config = ConfigDict(populate_by_name=True)

    reason: Optional[str] = None
    expected_volume: Optional[str] = Field(None, alias="expectedVolume")
    area_code: Optional[str] = Field(None, alias="areaCode")
    display_name: Optional[str] = Field(None, alias="displayName")
    profile_picture_url: Optional[str] = Field(None, alias="profilePictureUrl")


class UpdateNumberRequest(BaseModel):
    """Update a phone number's editable fields."""

    model_config = ConfigDict(populate_by_name=True)

    alias: Optional[str] = None
    is_default: Optional[bool] = Field(None, alias="isDefault")
    name: Optional[str] = None
    description: Optional[str] = None
