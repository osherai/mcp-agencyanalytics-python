"""Tests for AgencyAnalytics API client."""

import json
import pytest
from unittest.mock import patch, Mock

from agencyanalytics_mcp.client import AgencyAnalyticsClient, AgencyAnalyticsAPIError
from agencyanalytics_mcp.config import AgencyAnalyticsConfig


@pytest.fixture
def client(sample_config):
    """Create a test client."""
    return AgencyAnalyticsClient(sample_config)


class TestAuthHeader:
    """Tests for authentication header building."""

    def test_auth_header_format(self, client):
        """Test that auth header uses Basic auth with empty username."""
        assert client._auth_header.startswith("Basic ")
        assert len(client._auth_header) > len("Basic ")

    def test_auth_header_encodes_correctly(self):
        """Test auth header encodes API key correctly."""
        import base64

        config = AgencyAnalyticsConfig(api_key="my_secret_key")
        client = AgencyAnalyticsClient(config)

        encoded = client._auth_header.replace("Basic ", "")
        decoded = base64.b64decode(encoded).decode()
        assert decoded == ":my_secret_key"


class TestBuildPayload:
    """Tests for request payload building."""

    def test_basic_read_payload(self, client):
        """Test building a basic read payload."""
        payload = client._build_payload(
            asset="campaign",
            operation="read",
            fields=["id", "company"],
        )

        assert payload["provider"] == "agency-analytics-v2"
        assert payload["asset"] == "campaign"
        assert payload["operation"] == "read"
        assert payload["fields"] == ["id", "company"]
        assert payload["offset"] == 0
        assert payload["limit"] == 50

    def test_create_payload_with_rows(self, client):
        """Test building a create payload with data rows."""
        payload = client._build_payload(
            asset="user",
            operation="create",
            rows=[{"email": "test@test.com", "first_name": "Test"}],
        )

        assert payload["operation"] == "create"
        assert payload["rows"] == [{"email": "test@test.com", "first_name": "Test"}]

    def test_payload_with_filters(self, client):
        """Test building a payload with filters."""
        payload = client._build_payload(
            asset="campaign",
            operation="read",
            fields=["id"],
            filters={"id": 123},
        )

        assert payload["filters"] == {"id": 123}

    def test_payload_with_custom_pagination(self, client):
        """Test building a payload with custom pagination."""
        payload = client._build_payload(
            asset="campaign",
            operation="read",
            offset=50,
            limit=100,
        )

        assert payload["offset"] == 50
        assert payload["limit"] == 100


class TestRequest:
    """Tests for API request method."""

    def test_successful_request(self, client, sample_api_response):
        """Test a successful API request."""
        mock_response = Mock()
        mock_response.status_code = 200
        mock_response.json.return_value = sample_api_response

        with patch("httpx.Client") as mock_httpx:
            mock_client = Mock()
            mock_client.__enter__ = Mock(return_value=mock_client)
            mock_client.__exit__ = Mock(return_value=False)
            mock_client.post.return_value = mock_response
            mock_httpx.return_value = mock_client

            result = client._request({"test": "payload"})

        assert result == sample_api_response

    def test_auth_error_raises_exception(self, client):
        """Test that 401 raises AuthenticationError."""
        mock_response = Mock()
        mock_response.status_code = 401

        with patch("httpx.Client") as mock_httpx:
            mock_client = Mock()
            mock_client.__enter__ = Mock(return_value=mock_client)
            mock_client.__exit__ = Mock(return_value=False)
            mock_client.post.return_value = mock_response
            mock_httpx.return_value = mock_client

            with pytest.raises(AgencyAnalyticsAPIError, match="Authentication failed"):
                client._request({"test": "payload"})

    def test_api_error_raises_exception(self, client):
        """Test that 4xx/5xx raises APIError."""
        mock_response = Mock()
        mock_response.status_code = 500
        mock_response.json.return_value = {"message": "Internal server error"}
        mock_response.text = "Internal server error"

        with patch("httpx.Client") as mock_httpx:
            mock_client = Mock()
            mock_client.__enter__ = Mock(return_value=mock_client)
            mock_client.__exit__ = Mock(return_value=False)
            mock_client.post.return_value = mock_response
            mock_httpx.return_value = mock_client

            with pytest.raises(AgencyAnalyticsAPIError, match="API error"):
                client._request({"test": "payload"})


class TestClientMethods:
    """Tests for client convenience methods."""

    def test_get_campaigns_default_fields(self, client):
        """Test get_campaigns uses default fields."""
        with patch.object(client, "_request") as mock_request:
            mock_request.return_value = {"metadata": {}, "data": []}
            client.get_campaigns()

            call_args = mock_request.call_args[0][0]
            assert call_args["asset"] == "campaign"
            assert call_args["operation"] == "read"
            assert "id" in call_args["fields"]
            assert "company" in call_args["fields"]

    def test_get_campaign_by_id(self, client):
        """Test get_campaign filters by ID."""
        with patch.object(client, "_request") as mock_request:
            mock_request.return_value = {"metadata": {}, "data": []}
            client.get_campaign(123)

            call_args = mock_request.call_args[0][0]
            assert call_args["filters"] == {"id": 123}
            assert call_args["limit"] == 1

    def test_get_keywords_requires_campaign_id(self, client):
        """Test get_keywords includes campaign_id filter."""
        with patch.object(client, "_request") as mock_request:
            mock_request.return_value = {"metadata": {}, "data": []}
            client.get_keywords(campaign_id=123)

            call_args = mock_request.call_args[0][0]
            assert call_args["asset"] == "keyword"
            assert call_args["filters"] == {"campaign_id": 123}

    def test_create_login_grant(self, client):
        """Test create_login_grant sends correct payload."""
        with patch.object(client, "_request") as mock_request:
            mock_request.return_value = {"metadata": {}, "data": {}}
            client.create_login_grant(user_id=456)

            call_args = mock_request.call_args[0][0]
            assert call_args["asset"] == "login-grant"
            assert call_args["operation"] == "create"
            assert call_args["rows"] == [{"user_id": "456"}]

    def test_get_backlinks_with_campaign_filter(self, client):
        """Test get_backlinks with campaign_id filter."""
        with patch.object(client, "_request") as mock_request:
            mock_request.return_value = {"metadata": {}, "data": []}
            client.get_backlinks(campaign_id=123)

            call_args = mock_request.call_args[0][0]
            assert call_args["filters"] == {"campaign_id": 123}

    def test_get_backlinks_without_filter(self, client):
        """Test get_backlinks without campaign_id filter."""
        with patch.object(client, "_request") as mock_request:
            mock_request.return_value = {"metadata": {}, "data": []}
            client.get_backlinks()

            call_args = mock_request.call_args[0][0]
            assert "filters" not in call_args or call_args.get("filters") is None
