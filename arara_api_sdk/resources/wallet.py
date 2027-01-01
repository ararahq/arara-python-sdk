from datetime import date
from typing import Any, Dict, Optional, Union

from arara_api_sdk.models.wallet import (
    AutoRechargeSettingsDTO,
    UpdateAutoRechargeRequest,
    WalletTransactionPageDTO,
)
from arara_api_sdk.resources import BaseResource


def _period_params(
    page: int,
    size: int,
    date_from: Optional[Union[date, str]],
    date_to: Optional[Union[date, str]],
) -> Dict[str, Any]:
    """Build the query string of ``GET /v1/wallet/transactions``."""
    params: Dict[str, Any] = {"page": page, "size": size}
    if date_from:
        params["from"] = str(date_from)
    if date_to:
        params["to"] = str(date_to)
    return params


class WalletResource(BaseResource):
    """Resource for wallet transactions and auto-recharge settings."""

    def transactions(
        self,
        page: int = 0,
        size: int = 20,
        date_from: Optional[Union[date, str]] = None,
        date_to: Optional[Union[date, str]] = None,
    ) -> WalletTransactionPageDTO:
        """GET /v1/wallet/transactions — ledger page, optionally by period."""
        return self._http.request(
            "GET", "/v1/wallet/transactions",
            response_model=WalletTransactionPageDTO,
            params=_period_params(page, size, date_from, date_to),
        )

    async def transactions_async(
        self,
        page: int = 0,
        size: int = 20,
        date_from: Optional[Union[date, str]] = None,
        date_to: Optional[Union[date, str]] = None,
    ) -> WalletTransactionPageDTO:
        """GET /v1/wallet/transactions — ledger page asynchronously."""
        return await self._http.arequest(
            "GET", "/v1/wallet/transactions",
            response_model=WalletTransactionPageDTO,
            params=_period_params(page, size, date_from, date_to),
        )

    def get_auto_recharge(self) -> AutoRechargeSettingsDTO:
        """GET /v1/wallet/auto-recharge — settings synchronously."""
        return self._http.request(
            "GET", "/v1/wallet/auto-recharge",
            response_model=AutoRechargeSettingsDTO,
        )

    async def get_auto_recharge_async(self) -> AutoRechargeSettingsDTO:
        """GET /v1/wallet/auto-recharge — settings asynchronously."""
        return await self._http.arequest(
            "GET", "/v1/wallet/auto-recharge",
            response_model=AutoRechargeSettingsDTO,
        )

    def update_auto_recharge(
        self, request: UpdateAutoRechargeRequest
    ) -> AutoRechargeSettingsDTO:
        """PATCH /v1/wallet/auto-recharge — updates settings synchronously.

        Only a signed-in person can change this: the API refuses it to API
        keys (403 DASHBOARD_ONLY). Change it in the dashboard.
        """
        return self._http.request(
            "PATCH", "/v1/wallet/auto-recharge",
            response_model=AutoRechargeSettingsDTO,
            json=request.model_dump(mode="json", by_alias=True, exclude_none=True),
        )

    async def update_auto_recharge_async(
        self, request: UpdateAutoRechargeRequest
    ) -> AutoRechargeSettingsDTO:
        """PATCH /v1/wallet/auto-recharge — updates settings asynchronously.

        Only a signed-in person can change this: the API refuses it to API
        keys (403 DASHBOARD_ONLY). Change it in the dashboard.
        """
        return await self._http.arequest(
            "PATCH", "/v1/wallet/auto-recharge",
            response_model=AutoRechargeSettingsDTO,
            json=request.model_dump(mode="json", by_alias=True, exclude_none=True),
        )
