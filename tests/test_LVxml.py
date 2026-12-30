"""Regression tests for XML comments generated from LabVIEW labels."""

import xml.etree.ElementTree as ET
from types import SimpleNamespace

import pytest

from pylabview.LVblock import DFDS
from pylabview.LVdatafill import DataFillString
from pylabview.LVdatatype import TD_FULL_TYPE


def test_dfds_label_with_double_hyphen():
    vi = SimpleNamespace(textEncoding="mac_roman")
    block = DFDS(vi, None)
    field = DataFillString(vi, None, TD_FULL_TYPE.String, None, None)
    field.td = SimpleNamespace(label=b"String Input --str", purpose="")
    field.value = b"some -- data"
    section = block.createSection()
    section.content.append(field)
    root = ET.Element("Section")
    block.exportXMLSectionData(root, 0, section, "example")

    xml = ET.tostring(root)
    assert ET.fromstring(xml).findtext("DataFill/String") == "some -- data"
    assert b"<!-- String Input - -str -->" in xml
    assert field.td.label == b"String Input --str"


@pytest.mark.parametrize("text, expected", [
    ("a-b", "a-b"),
    ("a---b", "a- - -b"),
    ("trailing-", "trailing- "),
    ("-->", "- ->"),
])
def test_comment_hyphens(text, expected):
    root = ET.Element("Root")
    comment = ET.Comment(text)
    comment.tail = "a--b"
    root.append(comment)

    xml = ET.tostring(root, encoding="unicode")
    assert ET.fromstring(xml).text == "a--b"
    assert "<!--{}-->".format(expected) in xml
    assert comment.text == text
