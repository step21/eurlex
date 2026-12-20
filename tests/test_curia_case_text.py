from unittest.mock import Mock, call, patch

from requests import ConnectionError, HTTPError

from eurlex.eurlex import Eurlex


def test_curia_case_text_comes_from_its_own_document():
    list_url = "https://example.test/cases"
    urls = [f"https://example.test/case/{number}" for number in (1, 3, 4)]
    wrapped = ["x" * 24 + url + "y" * 19 for url in urls]
    listing = Mock(
        text=f"""
        <table>
          <tr><th>Case</th></tr>
          <tr><td><a name="C-1"></a><span><a href="{wrapped[0]}">First</a></span></td></tr>
          <tr><td><a name="C-2"></a></td></tr>
          <tr><td><a name="C-3"></a><span><a href="{wrapped[1]}">Third</a></span></td></tr>
          <tr><td><a name="C-4"></a><span><a href="{wrapped[2]}">Fourth</a></span></td></tr>
        </table>
        """
    )
    first = Mock(text='<div id="TexteOnly">First case text</div>')
    rejected = Mock(text='<div id="TexteOnly">Service unavailable</div>')
    rejected.raise_for_status.side_effect = HTTPError("503 Service Unavailable")
    with patch(
        "eurlex.eurlex.requests.get",
        side_effect=[listing, first, ConnectionError("offline"), rejected],
    ) as get:
        records = Eurlex().curia_scraper([list_url], limit=4)[list_url]

    assert get.call_args_list == [call(list_url), *(call(url) for url in urls)]
    assert records[1]["case_text"] == "First case text"
    for index in (2, 3, 4):
        assert "case_text" not in records[index]
