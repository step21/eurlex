import pytest

from eurlex.eurlex import Eurlex

limit = 10


@pytest.fixture
def eurlex_inst():
    eur = Eurlex()
    return eur


@pytest.fixture
def some_query(eurlex_inst):
    q = eurlex_inst.make_query(resource_type="caselaw", order=True, limit=limit)
    return q


def test_make_query(some_query):
    print(some_query)
    assert some_query
    assert "PREFIX" in some_query


"""tests diretive query and various options"""


def test_make_query_directive(eurlex_inst):
    # TODO - split this so each test only tests on thing
    directive_query = eurlex_inst.make_query(
        resource_type="directive",
        include_date=True,
        include_force=True,
        include_date_force=True,
        include_date_endvalid=True,
        include_date_transposed=True,
        include_date_lodged=True,
        include_lbs=True,
    )
    assert directive_query
    assert "PREFIX" and "DIR" in directive_query


"""Tests caselaw query and setting the options from directive query to False"""


def test_make_query_caselaw(eurlex_inst):
    caselaw_query = eurlex_inst.make_query(resource_type="caselaw")
    assert len(caselaw_query) > 100
    assert "PREFIX" in caselaw_query


"""Tests caselaw_proper query"""


def test_make_query_caselaw_proper(eurlex_inst):
    caselaw_query = eurlex_inst.make_query(resource_type="caselaw_proper")
    assert len(caselaw_query) > 100
    assert "PREFIX" in caselaw_query


def test_make_query_any(eurlex_inst):
    query = eurlex_inst.make_query(resource_type="any")
    assert len(query) > 100
    assert "PREFIX" in query


def test_make_query_regulation(eurlex_inst):
    query = eurlex_inst.make_query(resource_type="regulation")
    assert len(query) > 100
    assert "REG" in query


def test_make_query_decision(eurlex_inst):
    query = eurlex_inst.make_query(resource_type="decision")
    assert len(query) > 100
    assert "DEC" in query


def test_make_query_recommendation(eurlex_inst):
    query = eurlex_inst.make_query(resource_type="recommendation")
    assert len(query) > 100
    assert "REC" in query


def test_make_query_international_agreement(eurlex_inst):
    query = eurlex_inst.make_query(resource_type="international_agreement")
    assert len(query) > 100
    assert "AGREE_INTERNATION" in query


def test_make_query_ag_opinion(eurlex_inst):
    query = eurlex_inst.make_query(resource_type="ag_opinion")
    assert len(query) > 100
    assert "OPIN_AG" in query


def test_make_query_manual_requires_type(eurlex_inst):
    with pytest.raises(AssertionError):
        eurlex_inst.make_query(resource_type="manual")


def test_make_query_manual_with_type(eurlex_inst):
    query = eurlex_inst.make_query(
        resource_type="manual",
        manual_type="JUDG",
        include_advocate_general=True,
        include_court_procedure=True,
        include_court_formation=True,
        include_judge_rapporteur=True,
        include_court_scholarship=True,
    )
    assert query
    assert len(query) > 100
    assert "JUDG" in query


def test_make_query_directive_options(eurlex_inst):
    query = eurlex_inst.make_query(
        resource_type="directive",
        include_eurovoc=True,
        include_ecli=True,
        include_author=True,
        include_citations=True,
        include_directory=True,
        include_sector=9,
        include_proposal=True,
    )
    assert query
    assert "PREFIX" in query


def test_make_query_with_directory(eurlex_inst):
    query = eurlex_inst.make_query(
        resource_type="directive",
        include_directory=True,
        include_sector=True,
        include_proposal=True,
        directory="04.10.30.00",
        limit=10,
    )
    assert query
    assert "04.10.30.00" in query


def test_make_query_sector(eurlex_inst):
    query = eurlex_inst.make_query(
        resource_type="directive",
        include_directory=True,
        sector=9,
        include_proposal=True,
        limit=10,
    )
    assert query
    assert "9" in query


def test_make_query_proposal(eurlex_inst):
    query = eurlex_inst.make_query(resource_type="proposal")
    assert len(query) > 100
    assert "PROP" in query


def test_make_query_national_implementation(eurlex_inst):
    query = eurlex_inst.make_query(resource_type="national_implementation")
    assert len(query) > 100
    assert "MEAS_NATION_IMPL" in query


@pytest.mark.integration
def test_query_eurlex(some_query):
    # query, endpoint
    eur = Eurlex()
    q = eur.query_eurlex(some_query)
    assert len(q) == 10


@pytest.mark.integration
def test_download_xml_for_celex_path(eurlex_inst, tmp_path):
    filename = tmp_path / "notice.xml"
    result = eurlex_inst.download_xml(
        "http://publications.europa.eu/resource/celex/32016R0679",
        notice="object",
        filename=filename,
    )
    assert "xml" in result
    assert filename.is_file()


@pytest.mark.integration
def test_get_data(eurlex_inst):
    # url, data_type, notice, languages, include_breaks
    d = eurlex_inst.get_data("61962CJ0026", data_type="text")
    assert d
    assert len(d) > 500


"""Test extraction of metadata where extraction should work"""


@pytest.mark.integration
def test_get_data_extract_succeed(eurlex_inst):
    d = eurlex_inst.get_data(
        "http://publications.europa.eu/resource/cellar/7979a0c9-5699-4b63-b48d-13d8f1a6cc22",
        "title",
        extract_caselaw_metadata=True,
    )
    assert d["parties"] != "NaN"
    assert d["case_number"] != "NaN"


"""Test data extraction where it is expected to fail"""


@pytest.mark.integration
def test_get_data_extract_fail(eurlex_inst):
    d = eurlex_inst.get_data(
        "http://publications.europa.eu/resource/cellar/a01cca15-ed79-4ea3-bd7a-5f3aa57cbcda",
        "title",
        extract_caselaw_metadata=True,
    )
    assert d["title"] != "NaN"
    assert d["parties"] == "NaN"
    assert d["case_number"] == "NaN"


"""Testing getting the title without metadata extraction"""


@pytest.mark.integration
def test_get_data_no_extract(eurlex_inst):
    d = eurlex_inst.get_data(
        "http://publications.europa.eu/resource/cellar/7979a0c9-5699-4b63-b48d-13d8f1a6cc22",
        "title",
        extract_caselaw_metadata=False,
    )
    assert len(d["title"]) > 50
    assert d["parties"] == "NaN"
    assert d["case_number"] == "NaN"


@pytest.mark.integration
def test_get_data_pdf(eurlex_inst):
    d = eurlex_inst.get_data(
        "http://publications.europa.eu/resource/cellar/2ec360b3-e242-46db-9d5a-482d6f93dc12",
        "text",
    )
    assert isinstance(d, str)
    assert len(d) > 500


"""Test extraction of ids"""


@pytest.mark.integration
def test_get_data_ai_act_proposal_and_annexes(eurlex_inst):
    text = eurlex_inst.get_data("52021PC0206", "text", include_breaks=True)
    proposal, annexes = text.split("---documentbreak---")
    assert "EXPLANATORY MEMORANDUM" in proposal
    assert "ARTIFICIAL INTELLIGENCE TECHNIQUES AND APPROACHES" in annexes


@pytest.mark.integration
def test_get_data_ids(eurlex_inst):
    d = eurlex_inst.get_data(
        "http://publications.europa.eu/resource/cellar/7979a0c9-5699-4b63-b48d-13d8f1a6cc22",
        "ids",
    )
    assert d
    assert len(d) > 1


@pytest.mark.integration
@pytest.mark.parametrize("notice", ["branch", "tree"])
def test_download_xml_for_cellar_notice(eurlex_inst, tmp_path, notice):
    filename = tmp_path / "notice.xml"
    result = eurlex_inst.download_xml(
        "http://publications.europa.eu/resource/cellar/7979a0c9-5699-4b63-b48d-13d8f1a6cc22",
        notice=notice,
        filename=filename,
    )
    assert notice in result
    assert filename.is_file()


@pytest.mark.integration
def test_download_xml_uses_cellar_basename(eurlex_inst, monkeypatch, tmp_path):
    monkeypatch.chdir(tmp_path)
    cellar_id = "7979a0c9-5699-4b63-b48d-13d8f1a6cc22"
    result = eurlex_inst.download_xml(
        f"http://publications.europa.eu/resource/cellar/{cellar_id}",
        notice="object",
    )
    assert "object" in result
    assert (tmp_path / cellar_id).is_file()


# There was an error during data (text) acquisition at position index: 4928, resource: http://publications.europa.eu/resource/cellar/2ec360b3-e242-46db-9d5a-482d6f93dc12, error: Unsupported input type: <class 'bytes'>
