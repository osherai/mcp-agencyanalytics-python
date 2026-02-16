"""MCP server for AgencyAnalytics."""

import json
from typing import Any

from mcp.server.fastmcp import FastMCP

from .client import AgencyAnalyticsClient, AgencyAnalyticsAPIError
from .config import AgencyAnalyticsConfig

# Initialize MCP server
mcp = FastMCP(
    "AgencyAnalytics",
    instructions="Manage AgencyAnalytics data - campaigns, users, backlinks, keywords, and rankings",
)

# Global client instance (lazy initialization)
_client: AgencyAnalyticsClient | None = None


def get_client() -> AgencyAnalyticsClient:
    """Get or create the AgencyAnalytics client instance."""
    global _client
    if _client is None:
        config = AgencyAnalyticsConfig.from_env()
        _client = AgencyAnalyticsClient(config)
    return _client


def format_response(data: Any, summary: str | None = None) -> str:
    """Format response as JSON with optional summary."""
    if summary:
        return json.dumps({"summary": summary, "data": data}, indent=2, default=str)
    return json.dumps(data, indent=2, default=str)


# ==================== Campaign Tools ====================


@mcp.tool()
def list_campaigns(
    offset: int = 0,
    limit: int = 50,
) -> str:
    """List campaigns (clients) from AgencyAnalytics.

    Retrieves campaigns with pagination. Note: "Campaign" in the API
    corresponds to "Client" in the AgencyAnalytics UI (renamed Feb 2025).

    Args:
        offset: Pagination offset (default: 0)
        limit: Maximum number of results (default: 50)

    Returns:
        JSON array of campaigns with metadata

    Examples:
        - list_campaigns() - Get first 50 campaigns
        - list_campaigns(offset=50, limit=50) - Get next page of campaigns
    """
    try:
        client = get_client()
        response = client.get_campaigns(offset=offset, limit=limit)

        data = response.get("data", [])
        metadata = response.get("metadata", {})

        return json.dumps({
            "summary": f"Found {metadata.get('total_records', len(data))} campaigns",
            "total_records": metadata.get("total_records"),
            "total_pages": metadata.get("total_pages"),
            "offset": offset,
            "limit": limit,
            "campaigns": data,
        }, indent=2, default=str)

    except (AgencyAnalyticsAPIError, ValueError) as e:
        return f"ERROR: {e}"


@mcp.tool()
def get_campaign(campaign_id: int) -> str:
    """Get a single campaign (client) by ID.

    Retrieves detailed information about a specific campaign.

    Args:
        campaign_id: The AgencyAnalytics campaign ID

    Returns:
        JSON object with campaign details

    Examples:
        - get_campaign(campaign_id=123) - Get campaign with ID 123
    """
    try:
        client = get_client()
        response = client.get_campaign(campaign_id)

        data = response.get("data", [])
        campaign = data[0] if data else {}

        company = campaign.get("company", "Unknown")
        return format_response(
            campaign,
            summary=f"Campaign: {company} (ID: {campaign_id})",
        )

    except (AgencyAnalyticsAPIError, ValueError) as e:
        return f"ERROR: {e}"


@mcp.tool()
def create_campaign(
    url: str,
    company: str,
) -> str:
    """Create a new campaign (client) in AgencyAnalytics.

    Args:
        url: The website URL for the campaign
        company: The company/client name

    Returns:
        JSON object with created campaign data

    Examples:
        - create_campaign(url="https://example.com", company="Acme Corp")
    """
    try:
        client = get_client()
        response = client.create_campaign({"url": url, "company": company})

        return format_response(
            response.get("data", {}),
            summary=f"Created campaign for {company}",
        )

    except (AgencyAnalyticsAPIError, ValueError) as e:
        return f"ERROR: {e}"


@mcp.tool()
def update_campaign(
    campaign_id: int,
    url: str | None = None,
    company: str | None = None,
) -> str:
    """Update an existing campaign (client).

    Args:
        campaign_id: The campaign ID to update
        url: New website URL (optional)
        company: New company name (optional)

    Returns:
        JSON object with update result

    Examples:
        - update_campaign(campaign_id=123, company="New Name")
        - update_campaign(campaign_id=123, url="https://new-site.com")
    """
    try:
        data: dict[str, Any] = {}
        if url is not None:
            data["url"] = url
        if company is not None:
            data["company"] = company

        if not data:
            return "ERROR: No fields to update. Provide at least one of: url, company"

        client = get_client()
        response = client.update_campaign(campaign_id, data)

        return format_response(
            response.get("data", {}),
            summary=f"Updated campaign {campaign_id}",
        )

    except (AgencyAnalyticsAPIError, ValueError) as e:
        return f"ERROR: {e}"


@mcp.tool()
def delete_campaign(campaign_id: int) -> str:
    """Delete a campaign (client) from AgencyAnalytics.

    Args:
        campaign_id: The campaign ID to delete

    Returns:
        JSON object with deletion result

    Examples:
        - delete_campaign(campaign_id=123) - Delete campaign 123
    """
    try:
        client = get_client()
        response = client.delete_campaign(campaign_id)

        return format_response(
            response.get("data", {}),
            summary=f"Deleted campaign {campaign_id}",
        )

    except (AgencyAnalyticsAPIError, ValueError) as e:
        return f"ERROR: {e}"


# ==================== User Tools ====================


@mcp.tool()
def list_users(
    offset: int = 0,
    limit: int = 50,
) -> str:
    """List users from AgencyAnalytics.

    Retrieves all platform users with their details and roles.

    Args:
        offset: Pagination offset (default: 0)
        limit: Maximum number of results (default: 50)

    Returns:
        JSON array of users with metadata

    Examples:
        - list_users() - Get first 50 users
        - list_users(limit=100) - Get up to 100 users
    """
    try:
        client = get_client()
        response = client.get_users(offset=offset, limit=limit)

        data = response.get("data", [])
        metadata = response.get("metadata", {})

        return json.dumps({
            "summary": f"Found {metadata.get('total_records', len(data))} users",
            "total_records": metadata.get("total_records"),
            "total_pages": metadata.get("total_pages"),
            "offset": offset,
            "limit": limit,
            "users": data,
        }, indent=2, default=str)

    except (AgencyAnalyticsAPIError, ValueError) as e:
        return f"ERROR: {e}"


@mcp.tool()
def get_user(user_id: int) -> str:
    """Get a single user by ID.

    Retrieves detailed information about a specific user including
    their role, status, and campaign access.

    Args:
        user_id: The AgencyAnalytics user ID

    Returns:
        JSON object with user details

    Examples:
        - get_user(user_id=456) - Get user with ID 456
    """
    try:
        client = get_client()
        response = client.get_user(user_id)

        data = response.get("data", [])
        user = data[0] if data else {}

        name = f"{user.get('first_name', '')} {user.get('last_name', '')}".strip() or "Unknown"
        return format_response(
            user,
            summary=f"User: {name} (ID: {user_id})",
        )

    except (AgencyAnalyticsAPIError, ValueError) as e:
        return f"ERROR: {e}"


@mcp.tool()
def create_user(
    email: str,
    first_name: str,
    last_name: str,
    role: str = "client",
    campaign_access: str = "restricted",
    campaign_id: int | None = None,
) -> str:
    """Create a new user in AgencyAnalytics.

    Args:
        email: User email address
        first_name: User first name
        last_name: User last name
        role: User role (default: 'client')
        campaign_access: Access level - 'restricted' or 'all' (default: 'restricted')
        campaign_id: Campaign ID to grant access to (for restricted users)

    Returns:
        JSON object with created user data

    Examples:
        - create_user(email="john@example.com", first_name="John", last_name="Doe")
        - create_user(email="jane@acme.com", first_name="Jane", last_name="Smith", campaign_id=123)
    """
    try:
        data: dict[str, Any] = {
            "email": email,
            "first_name": first_name,
            "last_name": last_name,
            "role": role,
            "campaign_access": campaign_access,
        }
        if campaign_id is not None:
            data["campaign_id"] = campaign_id

        client = get_client()
        response = client.create_user(data)

        return format_response(
            response.get("data", {}),
            summary=f"Created user {first_name} {last_name}",
        )

    except (AgencyAnalyticsAPIError, ValueError) as e:
        return f"ERROR: {e}"


@mcp.tool()
def update_user(
    user_id: int,
    email: str | None = None,
    first_name: str | None = None,
    last_name: str | None = None,
    role: str | None = None,
    campaign_access: str | None = None,
) -> str:
    """Update an existing user.

    Args:
        user_id: The user ID to update
        email: New email address (optional)
        first_name: New first name (optional)
        last_name: New last name (optional)
        role: New role (optional)
        campaign_access: New access level (optional)

    Returns:
        JSON object with update result

    Examples:
        - update_user(user_id=456, first_name="Jane")
        - update_user(user_id=456, role="admin")
    """
    try:
        data: dict[str, Any] = {}
        if email is not None:
            data["email"] = email
        if first_name is not None:
            data["first_name"] = first_name
        if last_name is not None:
            data["last_name"] = last_name
        if role is not None:
            data["role"] = role
        if campaign_access is not None:
            data["campaign_access"] = campaign_access

        if not data:
            return "ERROR: No fields to update. Provide at least one field."

        client = get_client()
        response = client.update_user(user_id, data)

        return format_response(
            response.get("data", {}),
            summary=f"Updated user {user_id}",
        )

    except (AgencyAnalyticsAPIError, ValueError) as e:
        return f"ERROR: {e}"


@mcp.tool()
def delete_user(user_id: int) -> str:
    """Delete a user from AgencyAnalytics.

    Args:
        user_id: The user ID to delete

    Returns:
        JSON object with deletion result

    Examples:
        - delete_user(user_id=456) - Delete user 456
    """
    try:
        client = get_client()
        response = client.delete_user(user_id)

        return format_response(
            response.get("data", {}),
            summary=f"Deleted user {user_id}",
        )

    except (AgencyAnalyticsAPIError, ValueError) as e:
        return f"ERROR: {e}"


# ==================== Backlink Tools ====================


@mcp.tool()
def list_backlinks(
    campaign_id: int | None = None,
    offset: int = 0,
    limit: int = 50,
) -> str:
    """List backlinks from AgencyAnalytics.

    Retrieves custom backlinks with optional filtering by campaign.

    Args:
        campaign_id: Filter by campaign ID (optional)
        offset: Pagination offset (default: 0)
        limit: Maximum number of results (default: 50)

    Returns:
        JSON array of backlinks with metadata

    Examples:
        - list_backlinks() - Get all backlinks
        - list_backlinks(campaign_id=123) - Get backlinks for campaign 123
        - list_backlinks(offset=50, limit=50) - Get next page
    """
    try:
        client = get_client()
        response = client.get_backlinks(
            campaign_id=campaign_id,
            offset=offset,
            limit=limit,
        )

        data = response.get("data", [])
        metadata = response.get("metadata", {})

        result: dict[str, Any] = {
            "summary": f"Found {metadata.get('total_records', len(data))} backlinks",
            "total_records": metadata.get("total_records"),
            "total_pages": metadata.get("total_pages"),
            "offset": offset,
            "limit": limit,
            "backlinks": data,
        }
        if campaign_id:
            result["campaign_id"] = campaign_id

        return json.dumps(result, indent=2, default=str)

    except (AgencyAnalyticsAPIError, ValueError) as e:
        return f"ERROR: {e}"


@mcp.tool()
def create_backlink(
    campaign_id: int,
    title: str,
    url: str,
    target_url: str,
    target_anchor: str | None = None,
    link_type: str | None = None,
    status: str | None = None,
    notes: str | None = None,
) -> str:
    """Create a new backlink in AgencyAnalytics.

    Args:
        campaign_id: The campaign to associate the backlink with
        title: Backlink title
        url: The page URL where the link appears
        target_url: The URL the link points to
        target_anchor: Anchor text of the link (optional)
        link_type: Type of link (optional)
        status: Backlink status (optional)
        notes: Additional notes (optional)

    Returns:
        JSON object with created backlink data

    Examples:
        - create_backlink(campaign_id=123, title="Blog Post", url="https://blog.com/post", target_url="https://client.com")
    """
    try:
        data: dict[str, Any] = {
            "campaign_id": campaign_id,
            "title": title,
            "url": url,
            "target_url": target_url,
        }
        if target_anchor is not None:
            data["target_anchor"] = target_anchor
        if link_type is not None:
            data["link_type"] = link_type
        if status is not None:
            data["status"] = status
        if notes is not None:
            data["notes"] = notes

        client = get_client()
        response = client.create_backlink(data)

        return format_response(
            response.get("data", {}),
            summary=f"Created backlink: {title}",
        )

    except (AgencyAnalyticsAPIError, ValueError) as e:
        return f"ERROR: {e}"


@mcp.tool()
def update_backlink(
    backlink_id: int,
    title: str | None = None,
    url: str | None = None,
    target_url: str | None = None,
    target_anchor: str | None = None,
    status: str | None = None,
    notes: str | None = None,
) -> str:
    """Update an existing backlink.

    Args:
        backlink_id: The backlink ID to update
        title: New title (optional)
        url: New page URL (optional)
        target_url: New target URL (optional)
        target_anchor: New anchor text (optional)
        status: New status (optional)
        notes: New notes (optional)

    Returns:
        JSON object with update result

    Examples:
        - update_backlink(backlink_id=789, status="active")
        - update_backlink(backlink_id=789, notes="Confirmed live")
    """
    try:
        data: dict[str, Any] = {}
        if title is not None:
            data["title"] = title
        if url is not None:
            data["url"] = url
        if target_url is not None:
            data["target_url"] = target_url
        if target_anchor is not None:
            data["target_anchor"] = target_anchor
        if status is not None:
            data["status"] = status
        if notes is not None:
            data["notes"] = notes

        if not data:
            return "ERROR: No fields to update. Provide at least one field."

        client = get_client()
        response = client.update_backlink(backlink_id, data)

        return format_response(
            response.get("data", {}),
            summary=f"Updated backlink {backlink_id}",
        )

    except (AgencyAnalyticsAPIError, ValueError) as e:
        return f"ERROR: {e}"


@mcp.tool()
def delete_backlink(backlink_id: int) -> str:
    """Delete a backlink from AgencyAnalytics.

    Args:
        backlink_id: The backlink ID to delete

    Returns:
        JSON object with deletion result

    Examples:
        - delete_backlink(backlink_id=789) - Delete backlink 789
    """
    try:
        client = get_client()
        response = client.delete_backlink(backlink_id)

        return format_response(
            response.get("data", {}),
            summary=f"Deleted backlink {backlink_id}",
        )

    except (AgencyAnalyticsAPIError, ValueError) as e:
        return f"ERROR: {e}"


# ==================== Keyword Tools ====================


@mcp.tool()
def list_keywords(
    campaign_id: int,
    offset: int = 0,
    limit: int = 50,
) -> str:
    """List keywords for a campaign.

    Retrieves keywords tracked for a specific campaign. Keywords can only
    be queried one campaign at a time.

    Args:
        campaign_id: The campaign ID (required)
        offset: Pagination offset (default: 0)
        limit: Maximum number of results (default: 50)

    Returns:
        JSON array of keywords with metadata

    Examples:
        - list_keywords(campaign_id=123) - Get keywords for campaign 123
        - list_keywords(campaign_id=123, limit=100) - Get more keywords
    """
    try:
        client = get_client()
        response = client.get_keywords(
            campaign_id=campaign_id,
            offset=offset,
            limit=limit,
        )

        data = response.get("data", [])
        metadata = response.get("metadata", {})

        return json.dumps({
            "summary": f"Found {metadata.get('total_records', len(data))} keywords for campaign {campaign_id}",
            "campaign_id": campaign_id,
            "total_records": metadata.get("total_records"),
            "total_pages": metadata.get("total_pages"),
            "offset": offset,
            "limit": limit,
            "keywords": data,
        }, indent=2, default=str)

    except (AgencyAnalyticsAPIError, ValueError) as e:
        return f"ERROR: {e}"


# ==================== Ranking Tools ====================


@mcp.tool()
def get_keyword_rankings(
    campaign_id: int,
    offset: int = 0,
    limit: int = 50,
) -> str:
    """Get keyword rankings for a campaign.

    Retrieves detailed keyword ranking data including Google, Google Mobile,
    Google Places, and Bing rankings with change tracking.

    Args:
        campaign_id: The campaign ID (required)
        offset: Pagination offset (default: 0)
        limit: Maximum number of results (default: 50)

    Returns:
        JSON array of keyword rankings with search engine positions,
        ranking changes, SERP URLs, and search volume data

    Examples:
        - get_keyword_rankings(campaign_id=123) - Get rankings for campaign 123
        - get_keyword_rankings(campaign_id=123, limit=100) - Get more rankings
    """
    try:
        client = get_client()
        response = client.get_keyword_rankings(
            campaign_id=campaign_id,
            offset=offset,
            limit=limit,
        )

        data = response.get("data", [])
        metadata = response.get("metadata", {})

        return json.dumps({
            "summary": f"Found {metadata.get('total_records', len(data))} keyword rankings for campaign {campaign_id}",
            "campaign_id": campaign_id,
            "total_records": metadata.get("total_records"),
            "total_pages": metadata.get("total_pages"),
            "offset": offset,
            "limit": limit,
            "rankings": data,
        }, indent=2, default=str)

    except (AgencyAnalyticsAPIError, ValueError) as e:
        return f"ERROR: {e}"


@mcp.tool()
def get_campaign_rankings(
    campaign_id: int,
    offset: int = 0,
    limit: int = 50,
) -> str:
    """Get aggregate campaign ranking data over time.

    Retrieves historical ranking trends for a campaign including average
    positions, ranking distribution (1-3, 4-10, 11-20, etc.), and
    changes across Google, Google Mobile, Google Places, and Bing.

    Args:
        campaign_id: The campaign ID (required)
        offset: Pagination offset (default: 0)
        limit: Maximum number of results (default: 50)

    Returns:
        JSON array of campaign ranking snapshots over time with
        distribution breakdowns and competitor data

    Examples:
        - get_campaign_rankings(campaign_id=123) - Get ranking trends
        - get_campaign_rankings(campaign_id=123, limit=30) - Get last 30 data points
    """
    try:
        client = get_client()
        response = client.get_campaign_rankings(
            campaign_id=campaign_id,
            offset=offset,
            limit=limit,
        )

        data = response.get("data", [])
        metadata = response.get("metadata", {})

        return json.dumps({
            "summary": f"Found {metadata.get('total_records', len(data))} ranking snapshots for campaign {campaign_id}",
            "campaign_id": campaign_id,
            "total_records": metadata.get("total_records"),
            "total_pages": metadata.get("total_pages"),
            "offset": offset,
            "limit": limit,
            "rankings": data,
        }, indent=2, default=str)

    except (AgencyAnalyticsAPIError, ValueError) as e:
        return f"ERROR: {e}"


# ==================== Competitor Tools ====================


@mcp.tool()
def create_competitor(
    campaign_id: int,
    url: str,
) -> str:
    """Add a competitor to a campaign.

    Args:
        campaign_id: The campaign ID to add the competitor to
        url: The competitor website URL

    Returns:
        JSON object with created competitor data

    Examples:
        - create_competitor(campaign_id=123, url="https://competitor.com")
    """
    try:
        client = get_client()
        response = client.create_competitor({
            "campaign_id": campaign_id,
            "url": url,
        })

        return format_response(
            response.get("data", {}),
            summary=f"Added competitor {url} to campaign {campaign_id}",
        )

    except (AgencyAnalyticsAPIError, ValueError) as e:
        return f"ERROR: {e}"


# ==================== Tag Tools ====================


@mcp.tool()
def create_tag(name: str) -> str:
    """Create a new tag in AgencyAnalytics.

    Args:
        name: The tag name

    Returns:
        JSON object with created tag data

    Examples:
        - create_tag(name="priority") - Create a "priority" tag
    """
    try:
        client = get_client()
        response = client.create_tag({"name": name})

        return format_response(
            response.get("data", {}),
            summary=f"Created tag: {name}",
        )

    except (AgencyAnalyticsAPIError, ValueError) as e:
        return f"ERROR: {e}"


# ==================== SSO Tools ====================


@mcp.tool()
def create_login_grant(user_id: int) -> str:
    """Generate an SSO login token for a user.

    Creates a one-time login URL that can be used to log a user into
    AgencyAnalytics without requiring their password. Useful for
    embedding reports or creating custom login pages.

    Args:
        user_id: The user ID to generate a login token for

    Returns:
        JSON object with login token, URL, and expiration info

    Examples:
        - create_login_grant(user_id=456) - Generate SSO link for user 456
    """
    try:
        client = get_client()
        response = client.create_login_grant(user_id)

        return format_response(
            response.get("data", {}),
            summary=f"Generated login grant for user {user_id}",
        )

    except (AgencyAnalyticsAPIError, ValueError) as e:
        return f"ERROR: {e}"


# ==================== Main Entry Point ====================


def main():
    """Run the AgencyAnalytics MCP server."""
    mcp.run()


if __name__ == "__main__":
    main()
