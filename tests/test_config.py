"""Tests for configuration management."""

import os
import pytest
from unittest.mock import patch

from agencyanalytics_mcp.config import AgencyAnalyticsConfig


class TestAgencyAnalyticsConfig:
    """Tests for AgencyAnalyticsConfig."""

    def test_from_env_with_valid_key(self):
        """Test loading config with valid API key."""
        with patch.dict(os.environ, {"AGENCYANALYTICS_API_KEY": "test_key_123"}):
            config = AgencyAnalyticsConfig.from_env()

        assert config.api_key == "test_key_123"
        assert config.base_url == "https://apirequest.app/query"

    def test_from_env_with_custom_base_url(self):
        """Test loading config with custom base URL."""
        with patch.dict(os.environ, {
            "AGENCYANALYTICS_API_KEY": "test_key_123",
            "AGENCYANALYTICS_BASE_URL": "https://custom.api.com/query",
        }):
            config = AgencyAnalyticsConfig.from_env()

        assert config.base_url == "https://custom.api.com/query"

    def test_from_env_missing_api_key(self):
        """Test error when API key is missing."""
        with patch("agencyanalytics_mcp.config.load_dotenv"), \
             patch.dict(os.environ, {}, clear=True):
            with pytest.raises(ValueError, match="AGENCYANALYTICS_API_KEY"):
                AgencyAnalyticsConfig.from_env()

    def test_from_env_empty_api_key(self):
        """Test error when API key is empty."""
        with patch.dict(os.environ, {"AGENCYANALYTICS_API_KEY": "  "}):
            with pytest.raises(ValueError, match="AGENCYANALYTICS_API_KEY"):
                AgencyAnalyticsConfig.from_env()

    def test_direct_construction(self):
        """Test direct construction of config."""
        config = AgencyAnalyticsConfig(api_key="my_key")

        assert config.api_key == "my_key"
        assert config.base_url == "https://apirequest.app/query"
