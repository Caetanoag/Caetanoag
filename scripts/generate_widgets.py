"""Generate the public GitHub statistics cards for this README."""

import json
import os
import re
import shutil
import sys
from collections import Counter
from http.client import HTTPException
from pathlib import Path
from tempfile import TemporaryDirectory
from urllib.error import HTTPError
from urllib.parse import quote, urlencode, urlsplit
from urllib.request import HTTPRedirectHandler, Request, build_opener
from xml.etree import ElementTree as ET


USERNAME = "caetanoag"
API = "https://api.github.com"
OUTPUT = Path(__file__).resolve().parents[1] / "assets" / "widgets"
SVG_NS = "http://www.w3.org/2000/svg"
HIDDEN_LANGUAGES = {"CSS", "HTML", "Jupyter Notebook"}
LANGUAGE_COLORS = {
    "Assembly": "#6e4c13",
    "C": "#555555",
    "C++": "#f34b7d",
    "Go": "#00add8",
    "JavaScript": "#f1e05a",
    "Lua": "#000080",
    "Odin": "#60affe",
    "Python": "#3572a5",
    "QML": "#44a51c",
    "Rust": "#dea584",
    "Shell": "#89e051",
    "TypeScript": "#3178c6",
}

ACTIVITY_QUERY = """
query ProfileActivity($login: String!) {
  user(login: $login) {
    contributionsCollection {
      totalCommitContributions
      totalRepositoriesWithContributedCommits
      commitContributionsByRepository(maxRepositories: 100) {
        repository { visibility }
        contributions(first: 1) { totalCount }
      }
    }
    repositoriesContributedTo(first: 1, privacy: PUBLIC,
        includeUserRepositories: false,
        contributionTypes: [COMMIT, ISSUE, PULL_REQUEST, REPOSITORY]) {
      totalCount
    }
  }
}
"""


class WidgetError(Exception):
    pass


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


def request_json(url, *, token=None, payload=None):
    if urlsplit(url)[:2] != ("https", "api.github.com"):
        raise WidgetError("Expected a URL on the official GitHub API")

    headers = {"Accept": "application/vnd.github+json", "User-Agent": "caetanoag-readme-widgets"}
    body = None
    if payload is not None:
        headers["Content-Type"] = "application/json"
        body = json.dumps(payload).encode()
    else:
        headers["X-GitHub-Api-Version"] = "2022-11-28"
    if token:
        headers["Authorization"] = f"Bearer {token}"

    path = urlsplit(url).path
    try:
        request = Request(url, data=body, headers=headers)
        with build_opener(NoRedirect()).open(request, timeout=20) as response:
            return json.load(response), response.headers.get("Link", "")
    except HTTPError as error:
        with error:
            if error.code == 429 or (error.code == 403 and (
                error.headers.get("X-RateLimit-Remaining") == "0"
                or "Retry-After" in error.headers
            )):
                raise WidgetError(f"GitHub rate limit reached for {path}. Retry later.") from None
            # An installation token may be unable to read another repository's public metadata.
            if token and payload is None and (error.code == 404 or (
                error.code == 403 and "X-Accepted-GitHub-Permissions" in error.headers
            )):
                return request_json(url)
            detail = " (access denied or secondary rate limit)" if error.code == 403 else ""
            raise WidgetError(f"GitHub returned HTTP {error.code} for {path}{detail}") from None
    except (ValueError, UnicodeError):
        raise WidgetError(f"Invalid GitHub response for {path}") from None
    except (OSError, HTTPException):
        raise WidgetError(f"GitHub request failed or timed out for {path}") from None


def count(value, label):
    if type(value) is not int or value < 0:
        raise WidgetError(f"Invalid or missing GitHub count for {label}")
    return value


def public_repositories(expected_count, token):
    url = f"{API}/users/{USERNAME}/repos?type=owner&sort=full_name&per_page=100"
    repositories = []
    seen_pages = set()
    seen_ids = set()
    while url:
        if url in seen_pages:
            raise WidgetError("GitHub returned a repeated repository page")
        seen_pages.add(url)
        page, links = request_json(url, token=token)
        if not isinstance(page, list):
            raise WidgetError("Invalid repository page from GitHub")
        for repo in page:
            if not isinstance(repo, dict):
                raise WidgetError("Invalid repository entry from GitHub")
            repo_id = count(repo.get("id"), "repository ID")
            name = repo.get("name")
            owner = repo.get("owner")
            if (repo_id in seen_ids or not isinstance(name, str) or not name
                    or not isinstance(owner, dict) or not isinstance(owner.get("login"), str)
                    or owner["login"].lower() != USERNAME or repo.get("private") is not False
                    or type(repo.get("fork")) is not bool):
                raise WidgetError("Unexpected repository in the public repository list")
            seen_ids.add(repo_id)
            repositories.append(repo)
        next_page = re.search(r'<([^>]+)>\s*;\s*rel="next"', links)
        url = next_page[1] if next_page else None
    if len(repositories) != expected_count:
        raise WidgetError("The repository list does not match the public repository count")
    return repositories


def public_authored_count(kind):
    query = urlencode({"q": f"author:{USERNAME} is:public is:{kind}", "per_page": 1})
    result, _ = request_json(f"{API}/search/issues?{query}")
    if not isinstance(result, dict) or result.get("incomplete_results") is not False:
        raise WidgetError(f"Incomplete or invalid GitHub search results for {kind}")
    return count(result.get("total_count"), kind)


def public_activity(token):
    payload = {"query": ACTIVITY_QUERY, "variables": {"login": USERNAME}}
    result, _ = request_json(f"{API}/graphql", token=token, payload=payload)
    if not isinstance(result, dict):
        raise WidgetError("Invalid GitHub GraphQL response")
    if "errors" in result:
        errors = result["errors"]
        if isinstance(errors, list) and any(
            isinstance(error, dict) and error.get("type") == "RATE_LIMITED" for error in errors
        ):
            raise WidgetError("GitHub GraphQL rate limit reached. Retry later.")
        raise WidgetError("GitHub GraphQL rejected the profile activity query. Check token access.")

    try:
        user = result["data"]["user"]
        recent_repositories = count(user["repositoriesContributedTo"]["totalCount"], "contributed repos")
        collection = user["contributionsCollection"]
        reported_commits = count(collection["totalCommitContributions"], "commit contributions")
        reported_repos = count(collection["totalRepositoriesWithContributedCommits"], "commit repos")
        grouped = collection["commitContributionsByRepository"]
        if not isinstance(grouped, list):
            raise WidgetError("Invalid GitHub GraphQL commit groups")
        all_commits = public_commits = 0
        for group in grouped:
            visibility = group["repository"]["visibility"]
            if visibility not in ("PUBLIC", "PRIVATE", "INTERNAL"):
                raise WidgetError("Invalid repository visibility in GitHub GraphQL response")
            commits = count(group["contributions"]["totalCount"], "commits by repository")
            all_commits += commits
            if visibility == "PUBLIC":
                public_commits += commits
    except (KeyError, TypeError):
        raise WidgetError("Incomplete or invalid GitHub GraphQL profile activity") from None

    # The repository groups can be truncated. Compare both totals before using the public subset.
    if len(grouped) != reported_repos or all_commits != reported_commits:
        raise WidgetError("GitHub returned an incomplete breakdown of commit contributions")
    return public_commits, recent_repositories


def language_distribution(repositories, token):
    totals = Counter()
    for repo in repositories:
        if repo["fork"]:
            continue
        name = quote(repo["name"], safe="")
        languages, _ = request_json(f"{API}/repos/{USERNAME}/{name}/languages", token=token)
        if not isinstance(languages, dict):
            raise WidgetError(f"Invalid GitHub language data for {name}")
        for language, size in languages.items():
            size = count(size, f"language bytes in {name}")
            if not language.strip():
                raise WidgetError(f"Invalid GitHub language name for {name}")
            if size and language not in HIDDEN_LANGUAGES:
                totals[language] += size
    total_bytes = totals.total()
    return [(language, size / total_bytes) for language, size in
            sorted(totals.items(), key=lambda item: (-item[1], item[0]))]


def card(title, width):
    svg = ET.Element("svg", {
        "xmlns": SVG_NS, "width": str(width), "height": "165", "viewBox": f"0 0 {width} 165",
        "role": "img", "font-family": "-apple-system, BlinkMacSystemFont, Segoe UI, sans-serif",
        "font-size": "13", "fill": "#417e87",
    })
    ET.SubElement(svg, "title").text = title
    ET.SubElement(svg, "text", {"x": "25", "y": "32", "fill": "#006aff",
                                "font-size": "18", "font-weight": "600"}).text = title
    return svg


def stats_card(name, values):
    svg = card(f"{name}'s GitHub Stats", 304)
    rows = (
        ("Total Stars", "M8 1.5l2 4 4.5.7-3.2 3.1.7 4.5L8 11.7l-4 2.1.7-4.5-3.2-3.1L6 5.5z"),
        ("Commits (last 12 months)", "M1 8h4m6 0h4M11 8a3 3 0 1 1-6 0 3 3 0 0 1 6 0z"),
        ("Pull Requests", "M4 5v6m3-8h3a2 2 0 0 1 2 2v6M4 5a1.5 1.5 0 1 0 0-3 1.5 1.5 0 0 0 0 3z"
         "M4 14a1.5 1.5 0 1 0 0-3 1.5 1.5 0 0 0 0 3zm8 0a1.5 1.5 0 1 0 0-3 1.5 1.5 0 0 0 0 3z"),
        ("Issues", "M14 8a6 6 0 1 1-12 0 6 6 0 0 1 12 0zM8 5v3m0 2.5v.5"),
        ("Public Repositories", "M4 2h9v10H4a1.5 1.5 0 0 0 0 3h9M4 2a1.5 1.5 0 0 0-1.5 1.5v10M6 5h4"),
        ("Contributed to (recent)", "M2 8h12m-6-6v12"),
    )
    for index, ((label, icon), value) in enumerate(zip(rows, values, strict=True)):
        y = 55 + index * 18
        ET.SubElement(svg, "path", {"d": icon, "transform": f"translate(25 {y - 12})",
                                    "fill": "none", "stroke": "#0579c3", "stroke-width": "1.3",
                                    "stroke-linecap": "round", "stroke-linejoin": "round"})
        ET.SubElement(svg, "text", {"x": "49", "y": str(y), "font-weight": "600"}).text = label
        ET.SubElement(svg, "text", {"x": "279", "y": str(y), "text-anchor": "end"}).text = f"{value:,}"
    return svg


def languages_card(distribution):
    svg = card("Most Used Languages", 300)
    if not distribution:
        ET.SubElement(svg, "text", {"x": "25", "y": "66"}).text = "No languages detected"
        return svg

    clip = ET.SubElement(svg, "clipPath", {"id": "language-bar"})
    ET.SubElement(clip, "rect", {"x": "25", "y": "47", "width": "250", "height": "8", "rx": "4"})
    bar = ET.SubElement(svg, "g", {"clip-path": "url(#language-bar)"})
    ET.SubElement(bar, "rect", {"x": "25", "y": "47", "width": "250", "height": "8", "fill": "#808080"})
    offset = 25.0
    for index, (language, share) in enumerate(distribution[:6]):
        color = LANGUAGE_COLORS.get(language, "#868e96")
        width = share * 250
        ET.SubElement(bar, "rect", {"x": f"{offset:.4f}", "y": "47", "width": f"{width:.4f}",
                                    "height": "8", "fill": color})
        offset += width
        x = 25 + 129 * (index % 2)
        y = 78 + 23 * (index // 2)
        ET.SubElement(svg, "circle", {"cx": str(x + 4), "cy": str(y - 4), "r": "4", "fill": color})
        ET.SubElement(svg, "text", {"x": str(x + 12), "y": str(y)}).text = f"{language} {share:.2%}"
    return svg


def write_widgets(output, stats, languages):
    documents = {}
    for filename, svg in (("stats.svg", stats), ("languages.svg", languages)):
        ET.indent(svg, space="  ")
        document = ET.tostring(svg, encoding="utf-8", xml_declaration=True) + b"\n"
        if ET.fromstring(document).tag != f"{{{SVG_NS}}}svg":
            raise WidgetError(f"Invalid SVG root in {filename}")
        documents[filename] = document

    output.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=output) as tmp:
        staging = Path(tmp)
        changed = {}
        for filename, document in documents.items():
            target = output / filename
            backup = None
            if target.exists():
                if target.read_bytes() == document:
                    continue
                backup = staging / f"{filename}.bak"
                shutil.copy2(target, backup)
            (staging / filename).write_bytes(document)
            changed[target] = backup

        replaced = []
        try:
            for target in changed:
                (staging / target.name).replace(target)
                replaced.append(target)
        except OSError:
            for target in reversed(replaced):
                backup = changed[target]
                if backup is None:
                    target.unlink()
                else:
                    backup.replace(target)
            raise


def main():
    try:
        token = os.environ.get("GITHUB_TOKEN")
        if not token:
            raise WidgetError("Set GITHUB_TOKEN to query GitHub GraphQL")
        profile, _ = request_json(f"{API}/users/{USERNAME}", token=token)
        if not isinstance(profile, dict) or "name" not in profile:
            raise WidgetError("Invalid GitHub profile response")
        name = profile["name"]
        if name is not None and not isinstance(name, str):
            raise WidgetError("Invalid name in GitHub profile response")
        repo_count = count(profile.get("public_repos"), "public repositories")
        repositories = public_repositories(repo_count, token)
        stars = sum(count(repo.get("stargazers_count"), "repository stars") for repo in repositories)
        commits, contributed_repos = public_activity(token)
        pulls = public_authored_count("pr")
        issues = public_authored_count("issue")
        stats = stats_card(name or USERNAME, (stars, commits, pulls, issues, repo_count, contributed_repos))
        languages = languages_card(language_distribution(repositories, token))
        write_widgets(OUTPUT, stats, languages)
    except (WidgetError, OSError, ET.ParseError) as error:
        print(f"Widget generation failed: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
