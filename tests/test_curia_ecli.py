from unittest.mock import Mock, patch

import pytest

from eurlex.eurlex import Eurlex


@pytest.mark.parametrize("suffix", ["1", "123"])
def test_curia_extracts_the_full_ecli(suffix):
    list_url = "https://example.test/cases"
    expected = f"ECLI:EU:C:2020:{suffix}"
    listing = Mock(
        text=f"""
        <table>
          <tr><th>Case</th></tr>
          <tr><td><a name="C-1"></a><i>Judgment ({expected}).</i></td></tr>
        </table>
        """
    )
    with patch("eurlex.eurlex.requests.get", return_value=listing):
        records = Eurlex().curia_scraper([list_url], limit=1)[list_url]

    assert records[1]["ecli"] == expected
