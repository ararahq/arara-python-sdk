import json
from uuid import uuid4

import httpx
import pytest

from arara_api_sdk.models.conversation import ConversationReplyRequest

REPLY = "https://api.arara.test/v1/conversations/reply"


def test_reply_sends_conversation_id_as_string(arara_client, respx_mock):
    """Test that the UUID is serialized instead of crashing the JSON encoder."""
    route = respx_mock.post(REPLY).mock(return_value=httpx.Response(200, json={}))
    conversation_id = uuid4()

    arara_client.conversations.reply(
        ConversationReplyRequest(conversation_id=conversation_id, body="Oi")
    )

    assert json.loads(route.calls[0].request.content) == {
        "conversationId": str(conversation_id),
        "body": "Oi",
    }


@pytest.mark.asyncio
async def test_reply_async_sends_conversation_id_as_string(arara_client, respx_mock):
    """Test the async reply path."""
    route = respx_mock.post(REPLY).mock(return_value=httpx.Response(200, json={}))
    conversation_id = uuid4()

    await arara_client.conversations.reply_async(
        ConversationReplyRequest(conversation_id=conversation_id, body="Oi")
    )

    sent = json.loads(route.calls[0].request.content)
    assert sent["conversationId"] == str(conversation_id)


def test_reply_can_send_only_a_file(arara_client, respx_mock):
    """Test that mediaUrl is sent and the body is optional."""
    route = respx_mock.post(REPLY).mock(return_value=httpx.Response(200, json={}))
    conversation_id = uuid4()

    arara_client.conversations.reply(
        ConversationReplyRequest(
            conversation_id=conversation_id, media_url="https://example.com/a.pdf"
        )
    )

    assert json.loads(route.calls[0].request.content) == {
        "conversationId": str(conversation_id),
        "mediaUrl": "https://example.com/a.pdf",
    }
