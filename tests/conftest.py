"""Shared test fixtures."""

import pytest

from agencyanalytics_mcp.config import AgencyAnalyticsConfig
from agencyanalytics_mcp.client import AgencyAnalyticsClient


@pytest.fixture
def sample_config():
    """Create a sample configuration for testing."""
    return AgencyAnalyticsConfig(
        api_key="test_api_key_123",
        base_url="https://apirequest.app/query",
    )


@pytest.fixture
def sample_campaign():
    """Sample campaign data."""
    return {
        "id": 123,
        "date_created": "2025-01-15 10:30:00",
        "date_modified": "2025-06-01 14:00:00",
        "url": "https://example.com",
        "company": "Acme Corp",
        "scope": "global",
        "account_id": 1,
    }


@pytest.fixture
def sample_user():
    """Sample user data."""
    return {
        "id": 456,
        "date_created": "2025-01-10 08:00:00",
        "date_modified": "2025-05-20 12:00:00",
        "email": "john@example.com",
        "username": "johndoe",
        "first_name": "John",
        "last_name": "Doe",
        "role": "client",
        "campaign_access": "restricted",
        "status": "active",
        "account_id": 1,
        "campaign_id": 123,
    }


@pytest.fixture
def sample_backlink():
    """Sample backlink data."""
    return {
        "id": 789,
        "title": "Guest Post on TechBlog",
        "status": "active",
        "date_created": "2025-03-01 09:00:00",
        "date_published": "2025-03-05 12:00:00",
        "url": "https://techblog.com/guest-post",
        "link_type": "guest_post",
        "target_anchor": "best SEO tools",
        "target_url": "https://example.com/seo-tools",
        "notes": "Published successfully",
        "campaign_id": 123,
        "domain_authority": 45,
        "page_authority": 32,
    }


@pytest.fixture
def sample_keyword_ranking():
    """Sample keyword ranking data."""
    return {
        "keywordId": 1001,
        "keywordPhrase": "best seo tools",
        "googleRanking": 5,
        "googleRankingChange": 2,
        "googleRankingUrl": "https://example.com/seo-tools",
        "googleMobileRanking": 7,
        "googleMobileRankingChange": -1,
        "bingRanking": 3,
        "bingRankingChange": 0,
        "localMonthlySearches": 2400,
    }


@pytest.fixture
def sample_api_response(sample_campaign):
    """Sample API response structure."""
    return {
        "metadata": {
            "total_pages": 1,
            "total_records": 1,
        },
        "data": [sample_campaign],
    }
