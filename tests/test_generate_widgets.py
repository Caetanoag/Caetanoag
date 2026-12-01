import io
import json
import tempfile
import unittest
from contextlib import redirect_stderr
from email.message import Message
from pathlib import Path
from unittest.mock import patch
from urllib.error import HTTPError
from xml.etree import ElementTree as ET

from scripts import generate_widgets as widgets


def repository(repo_id, name, *, fork=False, stars=0):
    return {"id": repo_id, "name": name, "owner": {"login": "Caetanoag"}, "private": False,
            "fork": fork, "stargazers_count": stars}


def activity_response():
    return {"data": {"user": {
        "repositoriesContributedTo": {"totalCount": 3},
        "contributionsCollection": {
            "totalCommitContributions": 7,
            "totalRepositoriesWithContributedCommits": 2,
            "commitContributionsByRepository": [
                {"repository": {"visibility": "PUBLIC"}, "contributions": {"totalCount": 5}},
                {"repository": {"visibility": "PRIVATE"}, "contributions": {"totalCount": 2}},
            ],
        },
    }}}


class GitHubRequestsTest(unittest.TestCase):
    @patch.object(widgets, "build_opener")
    def test_json_request_uses_timeout_and_authenticates_graphql(self, opener):
        response = io.BytesIO(b'{"data": {}}')
        response.headers = {"Link": "next page"}
        opener.return_value.open.return_value = response

        url = f"{widgets.API}/graphql"
        payload = {"query": "example"}
        self.assertEqual(widgets.request_json(url, token="test-token", payload=payload),
                         ({"data": {}}, "next page"))
        request = opener.return_value.open.call_args.args[0]
        self.assertEqual(request.get_method(), "POST")
        self.assertEqual(request.get_header("Authorization"), "Bearer test-token")
        self.assertEqual(json.loads(request.data), payload)
        self.assertEqual(opener.return_value.open.call_args.kwargs["timeout"], 20)

    @patch.object(widgets, "build_opener")
    def test_request_failures_are_reported(self, opener):
        url = f"{widgets.API}/users/caetanoag"
        open_url = opener.return_value.open
        for code, limit, message in ((403, "0", "rate limit"), (429, None, "rate limit"),
                                     (503, None, "HTTP 503")):
            with self.subTest(code=code):
                headers = Message()
                if limit is not None:
                    headers["X-RateLimit-Remaining"] = limit
                open_url.side_effect = HTTPError(url, code, "upstream error", headers, io.BytesIO())
                with self.assertRaisesRegex(widgets.WidgetError, message):
                    widgets.request_json(url)

        open_url.side_effect = TimeoutError
        with self.assertRaisesRegex(widgets.WidgetError, "timed out"):
            widgets.request_json(url)

        open_url.side_effect = None
        response = io.BytesIO(b'{"truncated":')
        response.headers = {}
        open_url.return_value = response
        with self.assertRaisesRegex(widgets.WidgetError, "Invalid GitHub response"):
            widgets.request_json(url)

    @patch.object(widgets, "build_opener")
    def test_refuses_non_github_url_before_network_access(self, opener):
        with self.assertRaisesRegex(widgets.WidgetError, "official GitHub API"):
            widgets.request_json("https://example.com/graphql", token="test-token")
        opener.assert_not_called()

    @patch.object(widgets, "build_opener")
    def test_public_metadata_retries_without_a_restricted_installation_token(self, opener):
        url = f"{widgets.API}/repos/caetanoag/example/languages"
        response = io.BytesIO(b'{"Python": 1}')
        response.headers = {}
        open_url = opener.return_value.open
        open_url.side_effect = [HTTPError(url, 404, "not found", Message(), io.BytesIO()), response]
        self.assertEqual(widgets.request_json(url, token="test-token"), ({"Python": 1}, ""))
        self.assertFalse(open_url.call_args.args[0].has_header("Authorization"))


class CollectionTest(unittest.TestCase):
    @patch.object(widgets, "request_json")
    def test_follows_repository_pagination(self, request):
        next_page = f"{widgets.API}/users/caetanoag/repos?page=2"
        first = repository(1, "first")
        second = repository(2, "second", fork=True)
        request.side_effect = [([first], f'<{next_page}>; rel="next", <{next_page}>; rel="last"'),
                               ([second], f'<{next_page}>; rel="last"')]

        self.assertEqual(widgets.public_repositories(2, "test-token"), [first, second])
        self.assertIn("per_page=100", request.call_args_list[0].args[0])
        request.assert_called_with(next_page, token="test-token")

    @patch.object(widgets, "request_json")
    def test_rejects_incomplete_or_repeated_repository_results(self, request):
        entry = repository(1, "first")
        for page in ([entry], [entry, entry], {"message": "error"}):
            with self.subTest(page=page):
                request.return_value = (page, "")
                with self.assertRaises(widgets.WidgetError):
                    widgets.public_repositories(2, "test-token")

        current_page = f"{widgets.API}/users/{widgets.USERNAME}/repos?type=owner&sort=full_name&per_page=100"
        request.return_value = ([], f'<{current_page}>; rel="next"')
        with self.assertRaisesRegex(widgets.WidgetError, "repeated repository page"):
            widgets.public_repositories(0, "test-token")

    @patch.object(widgets, "request_json")
    def test_search_count_is_public_and_rejects_partial_totals(self, request):
        request.return_value = ({"total_count": 9, "incomplete_results": False}, "")
        self.assertEqual(widgets.public_authored_count("pr"), 9)
        self.assertIn("author%3Acaetanoag+is%3Apublic+is%3Apr", request.call_args.args[0])

        for result in ({"total_count": 1, "incomplete_results": True},
                       {"total_count": True, "incomplete_results": False}, {}):
            with self.subTest(result=result):
                request.return_value = (result, "")
                with self.assertRaises(widgets.WidgetError):
                    widgets.public_authored_count("issue")

    @patch.object(widgets, "request_json")
    def test_graphql_contributions_exclude_private_commits(self, request):
        request.return_value = (activity_response(), "")
        self.assertEqual(widgets.public_activity("test-token"), (5, 3))
        self.assertEqual(request.call_args.kwargs["token"], "test-token")
        self.assertEqual(request.call_args.kwargs["payload"]["variables"], {"login": "caetanoag"})

    @patch.object(widgets, "request_json")
    def test_graphql_errors_and_truncated_data_are_rejected(self, request):
        partial_data = activity_response()
        partial_data["data"]["user"]["contributionsCollection"]["totalCommitContributions"] = 8
        cases = (({"data": None}, "Incomplete"),
                 (dict(activity_response(), errors=[{"type": "FORBIDDEN"}]), "Check token access"),
                 ({"errors": [{"type": "RATE_LIMITED"}]}, "rate limit"),
                 (partial_data, "incomplete breakdown"))
        for data, message in cases:
            with self.subTest(message=message):
                request.return_value = (data, "")
                with self.assertRaisesRegex(widgets.WidgetError, message):
                    widgets.public_activity("test-token")

    @patch.object(widgets, "request_json")
    def test_language_bytes_are_aggregated_and_sorted_before_calculating_shares(self, request):
        request.side_effect = [({"TypeScript": 100, "CSS": 800, "C": 20}, ""),
                               ({"C++": 30, "Python": 30, "C": 20}, "")]
        repos = [repository(1, "first"), repository(2, "second"), repository(3, "fork", fork=True)]
        self.assertEqual(widgets.language_distribution(repos, "test-token"),
                         [("TypeScript", 0.5), ("C", 0.2), ("C++", 0.15), ("Python", 0.15)])
        self.assertEqual(request.call_count, 2)
        self.assertTrue(request.call_args.args[0].endswith("/second/languages"))

    @patch.object(widgets, "request_json")
    def test_empty_and_invalid_language_data(self, request):
        self.assertEqual(widgets.language_distribution([], "test-token"), [])
        request.assert_not_called()
        repos = [repository(1, "empty")]
        for data in ({}, {"C": 0}, {"Jupyter Notebook": 10, "HTML": 20}):
            with self.subTest(data=data):
                request.return_value = (data, "")
                self.assertEqual(widgets.language_distribution(repos, "test-token"), [])
        for data in ([], {"C": -1}, {"C": "10"}, {"": 10}):
            with self.subTest(data=data):
                request.return_value = (data, "")
                with self.assertRaises(widgets.WidgetError):
                    widgets.language_distribution(repos, "test-token")


class SvgTest(unittest.TestCase):
    def setUp(self):
        self.output = Path(self.enterContext(tempfile.TemporaryDirectory()))
        self.stats_file = self.output / "stats.svg"
        self.languages_file = self.output / "languages.svg"
        self.ns = {"s": widgets.SVG_NS}

    def render(self, name="Caetano & <Friends>", distribution=()):
        stats = widgets.stats_card(name, (2, 15, 4, 3, 9, 1))
        languages = widgets.languages_card(distribution)
        widgets.write_widgets(self.output, stats, languages)

    def test_valid_xml_escaping_percentages_and_determinism(self):
        distribution = [("C & <Tools>", 0.8), ("C++", 0.2)]
        self.render(distribution=distribution)
        before = self.stats_file.read_bytes(), self.languages_file.read_bytes()
        self.render(distribution=distribution)
        self.assertEqual((self.stats_file.read_bytes(), self.languages_file.read_bytes()), before)

        for filename in (self.stats_file, self.languages_file):
            svg = ET.parse(filename).getroot()
            self.assertEqual(svg.tag, f"{{{widgets.SVG_NS}}}svg")
            self.assertEqual(svg.attrib["height"], "165")
        stats = ET.parse(self.stats_file)
        self.assertEqual(stats.findtext("s:title", namespaces=self.ns), "Caetano & <Friends>'s GitHub Stats")
        labels = ET.parse(self.languages_file).findall("s:text", self.ns)
        self.assertEqual([label.text for label in labels[1:]], ["C & <Tools> 80.00%", "C++ 20.00%"])

    def test_empty_language_card(self):
        self.render()
        self.assertIn("No languages detected", self.languages_file.read_text())

    def test_invalid_second_svg_preserves_both_existing_files(self):
        self.render()
        before = self.stats_file.read_bytes(), self.languages_file.read_bytes()
        with self.assertRaises(ET.ParseError):
            self.render(name="Changed", distribution=[("Invalid\x01XML", 1.0)])
        self.assertEqual((self.stats_file.read_bytes(), self.languages_file.read_bytes()), before)

    def test_second_replacement_failure_rolls_back_first_file(self):
        self.render()
        before = self.stats_file.read_bytes(), self.languages_file.read_bytes()
        replace = Path.replace

        def fail_second(source, target):
            if target == self.languages_file:
                raise OSError("simulated write failure")
            return replace(source, target)

        with patch.object(Path, "replace", autospec=True, side_effect=fail_second):
            with self.assertRaisesRegex(OSError, "simulated write failure"):
                self.render(name="Changed", distribution=[("C", 1.0)])
        self.assertEqual((self.stats_file.read_bytes(), self.languages_file.read_bytes()), before)

    @patch.dict(widgets.os.environ, {"GITHUB_TOKEN": "test-token"})
    @patch.object(widgets, "request_json")
    def test_main_generates_from_api_and_preserves_both_files_on_api_error(self, request):
        responses = [({"name": None, "public_repos": 2}, ""),
                     ([repository(1, "first", stars=3), repository(2, "fork", fork=True, stars=2)], ""),
                     (activity_response(), ""), ({"total_count": 9, "incomplete_results": False}, ""),
                     ({"total_count": 2, "incomplete_results": False}, "")]
        with patch.object(widgets, "OUTPUT", self.output):
            request.side_effect = [*responses, ({"Python": 100}, "")]
            self.assertEqual(widgets.main(), 0)
            before = self.stats_file.read_bytes(), self.languages_file.read_bytes()
            stats = ET.parse(self.stats_file)
            self.assertEqual(stats.findtext("s:title", namespaces=self.ns), "caetanoag's GitHub Stats")
            self.assertEqual([label.text for label in stats.findall("s:text[@text-anchor='end']", self.ns)],
                             ["5", "5", "9", "2", "2", "3"])

            request.side_effect = [*responses, widgets.WidgetError("simulated API failure")]
            with redirect_stderr(io.StringIO()) as error_log:
                self.assertEqual(widgets.main(), 1)
            self.assertIn("simulated API failure", error_log.getvalue())
            self.assertEqual((self.stats_file.read_bytes(), self.languages_file.read_bytes()), before)
