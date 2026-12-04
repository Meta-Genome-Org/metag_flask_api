import pandas as pd
import pytest

import app as flask_app

from tests.test_xml_parse_api import submission


@pytest.fixture
def client(monkeypatch):
    records = pd.DataFrame([
        {"id": 1, "workspace": 1,
         "xml_content": submission("base-material-info", "transversely-isotropic-choice",
                                   "tensile-modulus-trans", "0.8", "MPa")},
        {"id": 2, "workspace": 2,
         "xml_content": submission("base-material-info", "transversely-isotropic-choice",
                                   "tensile-modulus-trans", "9.9", "MPa")},
    ])
    monkeypatch.setattr(flask_app, "get_records", lambda: records)
    flask_app.app.config["TESTING"] = True
    with flask_app.app.test_client() as c:
        yield c


def test_index_lists_routes(client):
    response = client.get("/")

    assert response.status_code == 200
    assert "/avail_data" in response.get_json()["routes"]


def test_avail_data_returns_keywords(client):
    response = client.get("/avail_data")

    keywords = [item["keyword"] for item in response.get_json()]
    assert "bulk-density" in keywords
    assert "tensile-modulus" in keywords


def test_get_vals_only_includes_workspace_one(client):
    response = client.get("/get_vals/bulk-density")

    data = response.get_json()
    assert [item["id"] for item in data] == [1]
    assert data[0]["bulk-density"][0] == {"values": {"bulk-density": "0.8"}}


def test_get_pub_returns_details_and_image_pid(client, monkeypatch):
    publication = """<submission>
      <developer-section><pid>meta:9</pid></developer-section>
      <publication>
        <publication-authors><author-initials>C.</author-initials><author-surname>Lee</author-surname></publication-authors>
        <publication-title>T</publication-title>
        <publication-journal>J</publication-journal>
        <publication-year>2025</publication-year>
        <id>10.1/abc</id>
        <image-url>https://example.org/images/fig9.png</image-url>
      </publication>
    </submission>"""
    records = pd.DataFrame([{"id": 7, "workspace": 1, "xml_content": publication}])
    monkeypatch.setattr(flask_app, "get_records", lambda: records)

    data = client.get("/get_pub/7").get_json()

    assert data["title"] == "T"
    assert data["img_pid"] == "fig9.png"


def test_get_pub_without_image_has_null_img_pid(client, monkeypatch):
    publication = """<submission>
      <developer-section><pid>meta:9</pid></developer-section>
      <publication>
        <publication-authors><author-initials>C.</author-initials><author-surname>Lee</author-surname></publication-authors>
        <publication-title>T</publication-title>
        <publication-journal>J</publication-journal>
        <publication-year>2025</publication-year>
        <id>10.1/abc</id>
      </publication>
    </submission>"""
    records = pd.DataFrame([{"id": 8, "workspace": 1, "xml_content": publication}])
    monkeypatch.setattr(flask_app, "get_records", lambda: records)

    data = client.get("/get_pub/8").get_json()

    assert data["img_pid"] is None
