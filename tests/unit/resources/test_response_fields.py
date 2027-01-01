import httpx

from arara_api_sdk.models.contact import ContactMessagesResponse
from arara_api_sdk.models.number import NumbersResponseDTO
from arara_api_sdk.models.template import CreateTemplateRequest, TemplateResponse

BASE = "https://api.arara.test"


def test_number_card_exposes_waba_and_billing_fields():
    """Test the fields the numbers list answers."""
    numbers = NumbersResponseDTO.model_validate(
        {
            "numbers": [
                {
                    "id": "n",
                    "name": "Loja",
                    "phoneNumber": "+5511900000000",
                    "type": "DEDICATED",
                    "isDefault": True,
                    "status": "CONNECTED",
                    "qualityScore": "GREEN",
                    "messagingTier": "TIER_1K",
                    "provider": "GUPSHUP",
                    "messagesLast7d": 1,
                    "messagesLast30d": 2,
                    "deliveredLast30d": 2,
                    "provisionedByArara": False,
                    "wabaId": "w",
                    "isCoexistence": None,
                    "paidThroughAt": "2027-01-31T00:00:00Z",
                }
            ],
            "slot": {
                "used": 1,
                "max": 2,
                "included": 1,
                "planLabel": "Voo",
                "atCap": False,
                "noEntitlement": False,
                "monthlyPriceCents": 100,
                "monthlyTotalCents": 100,
            },
        }
    )

    card = numbers.numbers[0]
    assert (card.waba_id, card.delivered_last_30d) == ("w", 2)
    assert card.provisioned_by_arara is False
    assert card.paid_through_at.year == 2027
    assert numbers.slot.included == 1


def test_contact_message_exposes_times_and_shared_contacts():
    """Test the contact history item."""
    history = ContactMessagesResponse.model_validate(
        {
            "phone": "+5511900000000",
            "total": 1,
            "messages": [
                {
                    "id": "00000000-0000-0000-0000-000000000001",
                    "direction": "INBOUND",
                    "status": "DELIVERED",
                    "createdAt": "2026-12-31T12:00:00Z",
                    "contacts": [{"name": "Ana"}],
                    "times": {"receivedAt": "2026-12-31T12:00:00Z"},
                }
            ],
        }
    )

    assert history.messages[0].contacts == [{"name": "Ana"}]
    assert history.messages[0].times.received_at.year == 2026


def test_wallet_transactions_filter_by_period(arara_client, respx_mock):
    """Test from/to on the ledger and the receipt and FX fields."""
    route = respx_mock.get(f"{BASE}/v1/wallet/transactions").mock(
        return_value=httpx.Response(
            200,
            json={
                "content": [
                    {
                        "id": "tx",
                        "amount": 1,
                        "type": "CREDIT",
                        "mode": "LIVE",
                        "hasReceipt": True,
                        "fxRate": 5.5,
                    }
                ],
                "page": 0,
                "size": 20,
                "totalElements": 1,
                "totalPages": 1,
            },
        )
    )

    page = arara_client.wallet.transactions(
        date_from="2026-12-01", date_to="2026-12-31"
    )

    params = route.calls[0].request.url.params
    assert (params["from"], params["to"]) == ("2026-12-01", "2026-12-31")
    assert page.content[0].has_receipt is True
    assert str(page.content[0].fx_rate) == "5.5"


def test_templates_and_campaigns_filter_by_number(arara_client, respx_mock):
    """Test numberId on the lists and on template creation."""
    templates = respx_mock.get(f"{BASE}/v1/templates").mock(
        return_value=httpx.Response(
            200,
            json={
                "data": [],
                "pagination": {
                    "page": 0,
                    "size": 50,
                    "totalElements": 0,
                    "totalPages": 0,
                },
            },
        )
    )
    campaigns = respx_mock.get(f"{BASE}/v1/campaigns").mock(
        return_value=httpx.Response(
            200,
            json={
                "content": [
                    {
                        "id": "00000000-0000-0000-0000-000000000001",
                        "name": "c",
                        "status": "COMPLETED",
                        "templateName": "t",
                        "totalMessages": 1,
                        "totalCost": 0.1,
                        "senderNumber": "+5511900000000",
                    }
                ],
                "totalPages": 1,
                "totalElements": 1,
            },
        )
    )

    arara_client.templates.list(number_id="n-1")
    page = arara_client.campaigns.list(number_id="n-1")

    assert templates.calls[0].request.url.params["numberId"] == "n-1"
    assert campaigns.calls[0].request.url.params["numberId"] == "n-1"
    assert page.content[0].sender_number == "+5511900000000"


def test_template_numbers_and_number_id_on_create():
    """Test wabaId and numbers on the template and numberId on the request."""
    template = TemplateResponse.model_validate(
        {
            "id": "00000000-0000-0000-0000-000000000001",
            "name": "t",
            "formattedName": "t",
            "category": "UTILITY",
            "language": "pt_BR",
            "providerName": "GUPSHUP",
            "providerTemplateId": "p",
            "providerStatus": "APPROVED",
            "wabaId": "00000000-0000-0000-0000-000000000002",
            "numbers": [
                {
                    "id": "00000000-0000-0000-0000-000000000003",
                    "phoneNumber": "+5511900000000",
                    "label": "Loja",
                    "isDefault": True,
                }
            ],
            "createdAt": "2026-12-31T12:00:00Z",
        }
    )
    request = CreateTemplateRequest(
        name="t",
        category="UTILITY",
        body="Oi",
        number_id="00000000-0000-0000-0000-000000000003",
    )

    assert template.numbers[0].label == "Loja"
    assert str(template.waba_id).endswith("2")
    assert "numberId" in request.model_dump(by_alias=True, exclude_none=True)
