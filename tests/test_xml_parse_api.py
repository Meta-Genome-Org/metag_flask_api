import pytest

import xml_parse_api


def submission(section_tag, choice_tag, child_tag, value, unit):
    return f"""<?xml version="1.0" encoding="UTF-8"?>
<submission>
  <header/>
  <developer-section><pid>meta:1</pid></developer-section>
  <extra/>
  <{section_tag}>
    <bulk-density>{value}</bulk-density>
    <bulk-density-unit>g/cm³</bulk-density-unit>
    <{choice_tag}>
      <{child_tag}>
        <tensile-modulus-value>12.5</tensile-modulus-value>
        <tensile-modulus-unit>{unit}</tensile-modulus-unit>
        <tensile-modulus-conditions>room temperature</tensile-modulus-conditions>
      </{child_tag}>
    </{choice_tag}>
  </{section_tag}>
</submission>"""


def component_submission():
    return """<?xml version="1.0" encoding="UTF-8"?>
<submission>
  <header/>
  <developer-section><pid>meta:2</pid></developer-section>
  <extra/>
  <component-data/>
</submission>"""


def publication_submission():
    return """<?xml version="1.0" encoding="UTF-8"?>
<submission>
  <developer-section><pid>meta:3</pid></developer-section>
  <publication>
    <publication-authors>
      <author-initials>A.</author-initials>
      <author-surname>Smith</author-surname>
    </publication-authors>
    <publication-authors>
      <author-initials>B.</author-initials>
      <author-surname>Jones</author-surname>
    </publication-authors>
    <publication-title>Graphene metamaterials</publication-title>
    <publication-journal>Journal of Things</publication-journal>
    <publication-year>2024</publication-year>
    <id>10.1000/xyz</id>
    <image-url>https://example.org/images/fig1.png</image-url>
  </publication>
</submission>"""


def test_bulk_density_is_read_with_its_units():
    parsed = xml_parse_api.xml_control(
        submission("base-material-info", "transversely-isotropic-choice",
                   "tensile-modulus-trans", "0.8", "MPa")
    ).inspect_xml_api("bulk-density")

    assert parsed["bulk-density"] == [{"values": {"bulk-density": "0.8"}}, {"units": "g/cm³"}]
    assert parsed["submission_type"] == "base-material"
    assert parsed["sensitivity"] == "transversely-isotropic"


def test_directional_measure_is_read_with_its_units():
    parsed = xml_parse_api.xml_control(
        submission("metamaterial-material-info", "transversely-isotropic-choice",
                   "tensile-modulus-trans", "0.8", "MPa")
    ).inspect_xml_api("tensile-modulus")

    assert parsed["tensile-modulus"][0] == {"values": {"tensile-modulus-value": "12.5"}}
    assert parsed["tensile-modulus"][1] == {"units": "MPa"}
    assert parsed["submission_type"] == "metamaterial-material"


def test_measure_missing_from_submission_is_reported_as_none():
    parsed = xml_parse_api.xml_control(
        submission("base-material-info", "transversely-isotropic-choice",
                   "tensile-modulus-trans", "0.8", "MPa")
    ).inspect_xml_api("yield-strength")

    assert parsed["yield-strength"] == [{"values": None}, {"units": None}]


def test_component_submission_has_no_values():
    parsed = xml_parse_api.xml_control(component_submission()).inspect_xml_api("bulk-density")

    assert parsed["submission_type"] == "component"
    assert parsed["bulk-density"] == [{"values": {"bulk-density": None}}, {"units": None}]


def test_publication_details_are_extracted():
    details = xml_parse_api.xml_control(publication_submission()).print_publication_details_api()

    assert details == {
        "authors": "A. Smith, B. Jones",
        "title": "Graphene metamaterials",
        "journal": "Journal of Things",
        "year": "2024",
        "doi": "10.1000/xyz",
        "img": "https://example.org/images/fig1.png",
        "metaPid": "meta:3",
    }


def test_publication_without_image_has_no_img():
    xml = publication_submission().replace(
        "<image-url>https://example.org/images/fig1.png</image-url>", ""
    )
    details = xml_parse_api.xml_control(xml).print_publication_details_api()

    assert details["img"] is None


def test_malformed_xml_raises():
    with pytest.raises(Exception):
        xml_parse_api.xml_control("<submission><unclosed>").inspect_xml_api("bulk-density")
