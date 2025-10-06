import pytest

from refparser.providers.github_trending import GitHubTrending


@pytest.mark.asyncio  # type: ignore[misc]
async def test_github_trending_yields_items() -> None:
    prov = GitHubTrending()
    items = [it async for it in prov.run()]
    assert len(items) > 0
    assert items[0]["source"] == "github"
