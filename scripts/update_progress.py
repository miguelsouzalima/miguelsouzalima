"""Generate an SVG progress panel using public repository commit contributions."""
import json
import os
from pathlib import Path
from urllib.request import Request, urlopen
from datetime import datetime, timezone

QUERY = """
query($login: String!) {
  user(login: $login) {
    contributionsCollection {
      commitContributionsByRepository(maxRepositories: 100) {
        repository { isPrivate }
        contributions { totalCount }
      }
    }
  }
}
"""
request = Request(
    "https://api.github.com/graphql",
    data=json.dumps({"query": QUERY, "variables": {"login": "miguelsouzalima"}}).encode(),
    headers={"Authorization": "Bearer " + os.environ["GITHUB_TOKEN"],
             "Content-Type": "application/json", "User-Agent": "developer-journey"},
)
with urlopen(request, timeout=30) as response:
    result = json.load(response)
if result.get("errors"):
    raise RuntimeError("GitHub GraphQL query failed: " + str(result["errors"]))
repos = result["data"]["user"]["contributionsCollection"]["commitContributionsByRepository"]
commits = sum(r["contributions"]["totalCount"] for r in repos if not r["repository"]["isPrivate"])
xp = commits * 10
level = 1 + xp // 100
progress = xp % 100
date = datetime.now(timezone.utc).strftime("%Y-%m-%d")
svg = f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 900 150" role="img" aria-label="Developer XP: level {level}, {xp} XP">
<rect width="900" height="150" rx="12" fill="#14242a"/>
<g font-family="monospace">
<text x="25" y="34" font-size="20" font-weight="bold" fill="#7bdab8">Developer XP</text>
<text x="875" y="34" font-size="18" text-anchor="end" fill="#e5c17b">LEVEL {level}</text>
<rect x="25" y="49" width="850" height="16" rx="8" fill="#30433f"/>
<rect x="25" y="49" width="{850 * progress / 100}" height="16" rx="8" fill="#72d5ad"/>
<text x="25" y="89" font-size="14" fill="#c2d2d2">{xp} XP · {commits} public commit contributions</text>
<text x="875" y="89" text-anchor="end" font-size="14" fill="#c2d2d2">{progress}/100 to next level</text>
<text x="25" y="119" font-size="12" fill="#a3b9b5">Rolling 12 months · Up to 100 repositories · Updated {date} UTC</text>
<text x="25" y="137" font-size="11" fill="#a3b9b5">Activity, not skill level. Every contribution is a little XP.</text>
</g></svg>
"""
Path("assets/progress.svg").write_text(svg, encoding="utf-8")
