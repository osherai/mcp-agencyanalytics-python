"""Tests for MCP server tools."""

import json
import pytest
from unittest.mock import Mock, patch

from agencyanalytics_mcp import server
from agencyanalytics_mcp.client import AgencyAnalyticsAPIError


@pytest.fixture
def mock_client(sample_campaign, sample_user, sample_backlink, sample_keyword_ranking):
    """Create a mock AgencyAnalytics client."""
    client = Mock()

    # Campaign methods
    client.get_campaigns.return_value = {
        "metadata": {"total_records": 1, "total_pages": 1},
        "data": [sample_campaign],
    }
    client.get_campaign.return_value = {
        "metadata": {"total_records": 1, "total_pages": 1},
        "data": [sample_campaign],
    }
    client.create_campaign.return_value = {"data": sample_campaign}
    client.update_campaign.return_value = {"data": sample_campaign}
    client.delete_campaign.return_value = {"data": {}}

    # User methods
    client.get_users.return_value = {
        "metadata": {"total_records": 1, "total_pages": 1},
        "data": [sample_user],
    }
    client.get_user.return_value = {
        "metadata": {"total_records": 1, "total_pages": 1},
        "data": [sample_user],
    }
    client.create_user.return_value = {"data": sample_user}
    client.update_user.return_value = {"data": sample_user}
    client.delete_user.return_value = {"data": {}}

    # Backlink methods
    client.get_backlinks.return_value = {
        "metadata": {"total_records": 1, "total_pages": 1},
        "data": [sample_backlink],
    }
    client.create_backlink.return_value = {"data": sample_backlink}
    client.update_backlink.return_value = {"data": sample_backlink}
    client.delete_backlink.return_value = {"data": {}}

    # Keyword methods
    client.get_keywords.return_value = {
        "metadata": {"total_records": 1, "total_pages": 1},
        "data": [{"keyword_id": 1001}],
    }
    client.get_keyword_rankings.return_value = {
        "metadata": {"total_records": 1, "total_pages": 1},
        "data": [sample_keyword_ranking],
    }
    client.get_campaign_rankings.return_value = {
        "metadata": {"total_records": 1, "total_pages": 1},
        "data": [{"date": "2025-06-01", "googleRanking": 12.5}],
    }

    # Other methods
    client.create_competitor.return_value = {"data": {"id": 1}}
    client.create_tag.return_value = {"data": {"id": 1, "name": "priority"}}
    client.create_login_grant.return_value = {
        "data": {"token": "tkn.abc123", "login_url": "https://reports.example.com/login-token/tkn.abc123"},
    }

    return client


@pytest.fixture(autouse=True)
def reset_client():
    """Reset the global client before each test."""
    server._client = None
    yield
    server._client = None


class TestListCampaigns:
    """Tests for list_campaigns tool."""

    def test_list_campaigns_basic(self, mock_client, sample_campaign):
        """Test basic campaign listing."""
        with patch.object(server, "get_client", return_value=mock_client):
            result = server.list_campaigns()

        data = json.loads(result)
        assert "1 campaigns" in data["summary"]
        assert len(data["campaigns"]) == 1
        assert data["campaigns"][0]["company"] == "Acme Corp"

    def test_list_campaigns_with_pagination(self, mock_client):
        """Test campaign listing with pagination."""
        with patch.object(server, "get_client", return_value=mock_client):
            result = server.list_campaigns(offset=50, limit=25)

        data = json.loads(result)
        assert data["offset"] == 50
        assert data["limit"] == 25

    def test_list_campaigns_error_handling(self, mock_client):
        """Test error handling in list_campaigns."""
        mock_client.get_campaigns.side_effect = AgencyAnalyticsAPIError("API Error")

        with patch.object(server, "get_client", return_value=mock_client):
            result = server.list_campaigns()

        assert "ERROR:" in result
        assert "API Error" in result


class TestGetCampaign:
    """Tests for get_campaign tool."""

    def test_get_campaign_basic(self, mock_client, sample_campaign):
        """Test getting a single campaign."""
        with patch.object(server, "get_client", return_value=mock_client):
            result = server.get_campaign(campaign_id=123)

        data = json.loads(result)
        assert "Acme Corp" in data["summary"]
        assert data["data"]["company"] == "Acme Corp"


class TestListUsers:
    """Tests for list_users tool."""

    def test_list_users_basic(self, mock_client, sample_user):
        """Test basic user listing."""
        with patch.object(server, "get_client", return_value=mock_client):
            result = server.list_users()

        data = json.loads(result)
        assert "1 users" in data["summary"]
        assert data["users"][0]["email"] == "john@example.com"


class TestGetUser:
    """Tests for get_user tool."""

    def test_get_user_basic(self, mock_client, sample_user):
        """Test getting a single user."""
        with patch.object(server, "get_client", return_value=mock_client):
            result = server.get_user(user_id=456)

        data = json.loads(result)
        assert "John Doe" in data["summary"]


class TestCreateUser:
    """Tests for create_user tool."""

    def test_create_user_basic(self, mock_client):
        """Test creating a user."""
        with patch.object(server, "get_client", return_value=mock_client):
            result = server.create_user(
                email="test@test.com",
                first_name="Test",
                last_name="User",
            )

        data = json.loads(result)
        assert "Created user" in data["summary"]
        mock_client.create_user.assert_called_once()


class TestUpdateUser:
    """Tests for update_user tool."""

    def test_update_user_no_fields(self):
        """Test update_user with no fields returns error."""
        result = server.update_user(user_id=456)
        assert "ERROR:" in result
        assert "No fields to update" in result


class TestListBacklinks:
    """Tests for list_backlinks tool."""

    def test_list_backlinks_basic(self, mock_client, sample_backlink):
        """Test basic backlink listing."""
        with patch.object(server, "get_client", return_value=mock_client):
            result = server.list_backlinks()

        data = json.loads(result)
        assert "1 backlinks" in data["summary"]

    def test_list_backlinks_with_campaign_filter(self, mock_client):
        """Test backlink listing with campaign filter."""
        with patch.object(server, "get_client", return_value=mock_client):
            result = server.list_backlinks(campaign_id=123)

        data = json.loads(result)
        assert data["campaign_id"] == 123


class TestKeywordRankings:
    """Tests for get_keyword_rankings tool."""

    def test_get_keyword_rankings_basic(self, mock_client, sample_keyword_ranking):
        """Test getting keyword rankings."""
        with patch.object(server, "get_client", return_value=mock_client):
            result = server.get_keyword_rankings(campaign_id=123)

        data = json.loads(result)
        assert data["campaign_id"] == 123
        assert len(data["rankings"]) == 1


class TestCampaignRankings:
    """Tests for get_campaign_rankings tool."""

    def test_get_campaign_rankings_basic(self, mock_client):
        """Test getting campaign rankings."""
        with patch.object(server, "get_client", return_value=mock_client):
            result = server.get_campaign_rankings(campaign_id=123)

        data = json.loads(result)
        assert data["campaign_id"] == 123
        assert len(data["rankings"]) == 1


class TestCreateCompetitor:
    """Tests for create_competitor tool."""

    def test_create_competitor_basic(self, mock_client):
        """Test creating a competitor."""
        with patch.object(server, "get_client", return_value=mock_client):
            result = server.create_competitor(campaign_id=123, url="https://competitor.com")

        data = json.loads(result)
        assert "Added competitor" in data["summary"]


class TestCreateLoginGrant:
    """Tests for create_login_grant tool."""

    def test_create_login_grant_basic(self, mock_client):
        """Test generating a login grant."""
        with patch.object(server, "get_client", return_value=mock_client):
            result = server.create_login_grant(user_id=456)

        data = json.loads(result)
        assert "login grant" in data["summary"]
        assert "token" in data["data"]
