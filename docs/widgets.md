# README widgets

Run the generator and tests from the repository root with Python 3.11 or later.
The generator reads `GITHUB_TOKEN` from the environment for GitHub API requests. To
use an existing GitHub CLI login, pass its token to Python without printing it.

```bash
GITHUB_TOKEN="$(gh auth token --hostname github.com)" python3 -B scripts/generate_widgets.py
python3 -B -m unittest discover -s tests
```

In the repository's **Actions** tab, select **Update README widgets**, then
**Run workflow** on the default branch. The workflow runs daily at 06:17 UTC.
Edit `on.schedule` in [the workflow](../.github/workflows/update-widgets.yml) to
change the schedule. It uses the built-in `GITHUB_TOKEN` with `contents: write`
to publish the SVGs to the default branch.

| Metric | Definition |
| --- | --- |
| Stars | Sum of current stars on all public repositories owned by the profile, including forks. |
| Commits | Public commit contributions attributed to the profile by GitHub over the past year. |
| Pull requests and issues | Public items authored by the profile, across all states, as indexed by GitHub Search. |
| Public repositories | The profile's public repository count, including forks, checked against the paginated list. |
| Recent contributions | Public repositories outside the profile's own repositories with recent commit, issue, pull request, or repository contributions, as returned by GraphQL. GitHub does not specify the time window for this field. |
| Languages | Six leading languages by bytes in owned public non-fork repositories. Percentages use all included bytes. The gray remainder represents languages outside the top six. CSS, HTML, and Jupyter Notebook remain excluded. |

Public REST metadata requests use the token when possible. Search is unauthenticated
so its scope is public regardless of token permissions. Search totals depend on the
index and its repository scope. Both APIs are subject to GitHub rate limits. Commit
contributions follow GitHub's [profile counting rules](https://docs.github.com/en/account-and-profile/reference/profile-contributions-reference).
The grouped commit breakdown is capped at 100 repositories per query. The
generator checks its counts against the GraphQL totals before publishing and
fails if the breakdown or search is incomplete. GitHub scopes the Actions token
to the workflow repository. If the profile query is denied, the workflow fails
without publishing an update. Rate limits and other API errors likewise leave
the previously published cards in place.
