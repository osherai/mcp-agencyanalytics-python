"""Configuration management for AgencyAnalytics MCP server."""

import os
from dataclasses import dataclass

from dotenv import load_dotenv


@dataclass
class AgencyAnalyticsConfig:
    """AgencyAnalytics API configuration loaded from environment variables."""

    api_key: str
    base_url: str = "https://apirequest.app/query"

    @classmethod
    def from_env(cls) -> "AgencyAnalyticsConfig":
        """Load configuration from environment variables."""
        load_dotenv()

        api_key = os.getenv("AGENCYANALYTICS_API_KEY", "").strip()

        if not api_key:
            raise ValueError(
                "Missing required environment variable: AGENCYANALYTICS_API_KEY. "
                "Please set this in your .env file or environment."
            )

        return cls(
            api_key=api_key,
            base_url=os.getenv("AGENCYANALYTICS_BASE_URL", "https://apirequest.app/query"),
        )
