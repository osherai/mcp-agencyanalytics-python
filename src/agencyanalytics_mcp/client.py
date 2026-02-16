"""AgencyAnalytics REST API client wrapper."""

import base64
from typing import Any

import httpx

from .config import AgencyAnalyticsConfig


class AgencyAnalyticsAPIError(Exception):
    """Exception raised when AgencyAnalytics API returns an error."""

    def __init__(self, message: str, status_code: int | None = None):
        self.status_code = status_code
        super().__init__(message)


class AgencyAnalyticsClient:
    """API client for AgencyAnalytics.

    All requests are POST to a single endpoint with a JSON body specifying
    the provider, asset, operation, and parameters.
    """

    PROVIDER = "agency-analytics-v2"

    def __init__(self, config: AgencyAnalyticsConfig):
        self.config = config
        self._auth_header = self._build_auth_header()

    def _build_auth_header(self) -> str:
        """Build the Basic Auth header value.

        AgencyAnalytics uses HTTP Basic Auth with an empty username
        and the API key as the password.
        """
        credentials = f":{self.config.api_key}"
        encoded = base64.b64encode(credentials.encode()).decode()
        return f"Basic {encoded}"

    def _request(self, payload: dict[str, Any]) -> dict[str, Any]:
        """Make an authenticated request to the AgencyAnalytics API.

        Args:
            payload: The JSON request body

        Returns:
            JSON response data

        Raises:
            AgencyAnalyticsAPIError: If the API returns an error
        """
        with httpx.Client(timeout=30.0) as client:
            response = client.post(
                self.config.base_url,
                json=payload,
                headers={
                    "Content-Type": "application/json",
                    "Authorization": self._auth_header,
                },
            )

            if response.status_code == 401:
                raise AgencyAnalyticsAPIError(
                    "Authentication failed. Check your API key.",
                    status_code=401,
                )

            if response.status_code >= 400:
                try:
                    error_data = response.json()
                    error_msg = error_data.get("message", str(response.text))
                except Exception:
                    error_msg = response.text
                raise AgencyAnalyticsAPIError(
                    f"API error: {error_msg}",
                    status_code=response.status_code,
                )

            return response.json()

    def _build_payload(
        self,
        asset: str,
        operation: str,
        fields: list[str] | None = None,
        rows: list[dict[str, Any]] | None = None,
        sort: dict[str, str] | None = None,
        offset: int = 0,
        limit: int = 50,
        filters: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        """Build the standard request payload.

        Args:
            asset: The resource type (campaign, user, backlink, etc.)
            operation: The action (create, read, update, delete)
            fields: List of fields to return for read operations
            rows: Data rows for create/update/delete operations
            sort: Sort configuration
            offset: Pagination offset
            limit: Number of records per page
            filters: Filter conditions to apply

        Returns:
            Request payload dict
        """
        payload: dict[str, Any] = {
            "provider": self.PROVIDER,
            "asset": asset,
            "operation": operation,
        }

        if fields is not None:
            payload["fields"] = fields
        if rows is not None:
            payload["rows"] = rows
        if sort is not None:
            payload["sort"] = sort
        if filters is not None:
            payload["filters"] = filters

        payload["offset"] = offset
        payload["limit"] = limit

        return payload

    # ==================== Campaigns (Clients) ====================

    def get_campaigns(
        self,
        fields: list[str] | None = None,
        offset: int = 0,
        limit: int = 50,
    ) -> dict[str, Any]:
        """Read campaigns (clients).

        Args:
            fields: Fields to return (default: all standard fields)
            offset: Pagination offset
            limit: Number of records per page

        Returns:
            API response with metadata and data
        """
        if fields is None:
            fields = ["id", "date_created", "date_modified", "url", "company", "scope", "account_id"]

        payload = self._build_payload(
            asset="campaign",
            operation="read",
            fields=fields,
            offset=offset,
            limit=limit,
        )
        return self._request(payload)

    def get_campaign(self, campaign_id: int, fields: list[str] | None = None) -> dict[str, Any]:
        """Read a single campaign by ID.

        Args:
            campaign_id: The campaign ID
            fields: Fields to return

        Returns:
            API response with campaign data
        """
        if fields is None:
            fields = ["id", "date_created", "date_modified", "url", "company", "scope", "account_id"]

        payload = self._build_payload(
            asset="campaign",
            operation="read",
            fields=fields,
            filters={"id": campaign_id},
            limit=1,
        )
        return self._request(payload)

    def create_campaign(self, data: dict[str, Any]) -> dict[str, Any]:
        """Create a new campaign.

        Args:
            data: Campaign data (url, company, etc.)

        Returns:
            API response with created campaign
        """
        payload = self._build_payload(
            asset="campaign",
            operation="create",
            rows=[data],
        )
        return self._request(payload)

    def update_campaign(self, campaign_id: int, data: dict[str, Any]) -> dict[str, Any]:
        """Update an existing campaign.

        Args:
            campaign_id: The campaign ID to update
            data: Fields to update

        Returns:
            API response
        """
        row = {"id": campaign_id, **data}
        payload = self._build_payload(
            asset="campaign",
            operation="update",
            rows=[row],
        )
        return self._request(payload)

    def delete_campaign(self, campaign_id: int) -> dict[str, Any]:
        """Delete a campaign.

        Args:
            campaign_id: The campaign ID to delete

        Returns:
            API response
        """
        payload = self._build_payload(
            asset="campaign",
            operation="delete",
            rows=[{"id": campaign_id}],
        )
        return self._request(payload)

    # ==================== Users ====================

    def get_users(
        self,
        fields: list[str] | None = None,
        offset: int = 0,
        limit: int = 50,
    ) -> dict[str, Any]:
        """Read users.

        Args:
            fields: Fields to return (default: all standard fields)
            offset: Pagination offset
            limit: Number of records per page

        Returns:
            API response with metadata and data
        """
        if fields is None:
            fields = [
                "id", "date_created", "date_modified", "email", "username",
                "first_name", "last_name", "role", "campaign_access", "status",
                "account_id", "campaign_id",
            ]

        payload = self._build_payload(
            asset="user",
            operation="read",
            fields=fields,
            offset=offset,
            limit=limit,
        )
        return self._request(payload)

    def get_user(self, user_id: int, fields: list[str] | None = None) -> dict[str, Any]:
        """Read a single user by ID.

        Args:
            user_id: The user ID
            fields: Fields to return

        Returns:
            API response with user data
        """
        if fields is None:
            fields = [
                "id", "date_created", "date_modified", "email", "username",
                "first_name", "last_name", "role", "campaign_access", "status",
                "account_id", "campaign_id",
            ]

        payload = self._build_payload(
            asset="user",
            operation="read",
            fields=fields,
            filters={"id": user_id},
            limit=1,
        )
        return self._request(payload)

    def create_user(self, data: dict[str, Any]) -> dict[str, Any]:
        """Create a new user.

        Args:
            data: User data (email, first_name, last_name, role, etc.)

        Returns:
            API response with created user
        """
        payload = self._build_payload(
            asset="user",
            operation="create",
            rows=[data],
        )
        return self._request(payload)

    def update_user(self, user_id: int, data: dict[str, Any]) -> dict[str, Any]:
        """Update an existing user.

        Args:
            user_id: The user ID to update
            data: Fields to update

        Returns:
            API response
        """
        row = {"id": user_id, **data}
        payload = self._build_payload(
            asset="user",
            operation="update",
            rows=[row],
        )
        return self._request(payload)

    def delete_user(self, user_id: int) -> dict[str, Any]:
        """Delete a user.

        Args:
            user_id: The user ID to delete

        Returns:
            API response
        """
        payload = self._build_payload(
            asset="user",
            operation="delete",
            rows=[{"id": user_id}],
        )
        return self._request(payload)

    # ==================== Backlinks ====================

    def get_backlinks(
        self,
        campaign_id: int | None = None,
        fields: list[str] | None = None,
        offset: int = 0,
        limit: int = 50,
    ) -> dict[str, Any]:
        """Read backlinks, optionally filtered by campaign.

        Args:
            campaign_id: Optional campaign ID to filter by
            fields: Fields to return
            offset: Pagination offset
            limit: Number of records per page

        Returns:
            API response with metadata and data
        """
        if fields is None:
            fields = [
                "id", "title", "status", "date_created", "date_published",
                "url", "link_type", "target_anchor", "target_url", "notes",
                "campaign_id", "domain_authority", "page_authority",
            ]

        filters = None
        if campaign_id is not None:
            filters = {"campaign_id": campaign_id}

        payload = self._build_payload(
            asset="backlink",
            operation="read",
            fields=fields,
            filters=filters,
            offset=offset,
            limit=limit,
        )
        return self._request(payload)

    def create_backlink(self, data: dict[str, Any]) -> dict[str, Any]:
        """Create a new backlink.

        Args:
            data: Backlink data (title, url, target_url, campaign_id, etc.)

        Returns:
            API response with created backlink
        """
        payload = self._build_payload(
            asset="backlink",
            operation="create",
            rows=[data],
        )
        return self._request(payload)

    def update_backlink(self, backlink_id: int, data: dict[str, Any]) -> dict[str, Any]:
        """Update an existing backlink.

        Args:
            backlink_id: The backlink ID to update
            data: Fields to update

        Returns:
            API response
        """
        row = {"id": backlink_id, **data}
        payload = self._build_payload(
            asset="backlink",
            operation="update",
            rows=[row],
        )
        return self._request(payload)

    def delete_backlink(self, backlink_id: int) -> dict[str, Any]:
        """Delete a backlink.

        Args:
            backlink_id: The backlink ID to delete

        Returns:
            API response
        """
        payload = self._build_payload(
            asset="backlink",
            operation="delete",
            rows=[{"id": backlink_id}],
        )
        return self._request(payload)

    # ==================== Keywords (Read Only) ====================

    def get_keywords(
        self,
        campaign_id: int,
        fields: list[str] | None = None,
        offset: int = 0,
        limit: int = 50,
    ) -> dict[str, Any]:
        """Read keywords for a campaign.

        Args:
            campaign_id: The campaign ID (required)
            fields: Fields to return
            offset: Pagination offset
            limit: Number of records per page

        Returns:
            API response with metadata and data
        """
        if fields is None:
            fields = ["keyword_id"]

        payload = self._build_payload(
            asset="keyword",
            operation="read",
            fields=fields,
            filters={"campaign_id": campaign_id},
            offset=offset,
            limit=limit,
        )
        return self._request(payload)

    # ==================== Keyword Rankings (Read Only) ====================

    def get_keyword_rankings(
        self,
        campaign_id: int,
        offset: int = 0,
        limit: int = 50,
    ) -> dict[str, Any]:
        """Read keyword rankings for a campaign.

        Args:
            campaign_id: The campaign ID (required)
            offset: Pagination offset
            limit: Number of records per page

        Returns:
            API response with keyword ranking data
        """
        payload = self._build_payload(
            asset="keyword-rankings",
            operation="read",
            filters={"campaign_id": campaign_id},
            offset=offset,
            limit=limit,
        )
        return self._request(payload)

    # ==================== Campaign Rankings (Read Only) ====================

    def get_campaign_rankings(
        self,
        campaign_id: int,
        offset: int = 0,
        limit: int = 50,
    ) -> dict[str, Any]:
        """Read campaign rankings over time.

        Args:
            campaign_id: The campaign ID (required)
            offset: Pagination offset
            limit: Number of records per page

        Returns:
            API response with campaign ranking data
        """
        payload = self._build_payload(
            asset="campaign-rankings",
            operation="read",
            filters={"campaign_id": campaign_id},
            offset=offset,
            limit=limit,
        )
        return self._request(payload)

    # ==================== Competitors (Create Only) ====================

    def create_competitor(self, data: dict[str, Any]) -> dict[str, Any]:
        """Create a competitor.

        Args:
            data: Competitor data (campaign_id, url, etc.)

        Returns:
            API response with created competitor
        """
        payload = self._build_payload(
            asset="competitor",
            operation="create",
            rows=[data],
        )
        return self._request(payload)

    # ==================== Tags (Create Only) ====================

    def create_tag(self, data: dict[str, Any]) -> dict[str, Any]:
        """Create a tag.

        Args:
            data: Tag data

        Returns:
            API response with created tag
        """
        payload = self._build_payload(
            asset="tag",
            operation="create",
            rows=[data],
        )
        return self._request(payload)

    # ==================== Login Grant (SSO) ====================

    def create_login_grant(self, user_id: int) -> dict[str, Any]:
        """Generate an SSO login token for a user.

        Args:
            user_id: The user ID to generate a login token for

        Returns:
            API response with login token and URL
        """
        payload = self._build_payload(
            asset="login-grant",
            operation="create",
            rows=[{"user_id": str(user_id)}],
        )
        return self._request(payload)
