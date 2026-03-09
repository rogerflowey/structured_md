from __future__ import annotations

from collections import OrderedDict

import pytest

from structured_markdown import FieldParseError, parse_bold_kv_lines, render_bold_kv_lines


def test_parse_bold_kv_lines_ignores_blank_lines_and_preserves_order() -> None:
    text = "\n- **Version**: 3\n- **Status**: ACTIVE\n\n"

    assert parse_bold_kv_lines(text) == {"Version": "3", "Status": "ACTIVE"}


def test_parse_bold_kv_lines_supports_empty_values() -> None:
    assert parse_bold_kv_lines("- **Notes**:") == {"Notes": ""}


def test_parse_bold_kv_lines_rejects_invalid_lines() -> None:
    with pytest.raises(FieldParseError, match="invalid field line at line 1"):
        parse_bold_kv_lines("- Version: 3")


def test_parse_bold_kv_lines_rejects_invalid_keys() -> None:
    with pytest.raises(FieldParseError, match="invalid field line at line 1"):
        parse_bold_kv_lines("- **A**B**: value")


def test_parse_bold_kv_lines_rejects_duplicate_keys() -> None:
    text = "- **Version**: 3\n- **Version**: 4\n"

    with pytest.raises(FieldParseError, match="duplicate field key 'Version' at line 2"):
        parse_bold_kv_lines(text)


def test_render_bold_kv_lines_preserves_mapping_order() -> None:
    items = OrderedDict([("Version", "3"), ("Status", "ACTIVE")])

    assert render_bold_kv_lines(items) == "- **Version**: 3\n- **Status**: ACTIVE"


def test_render_bold_kv_lines_supports_empty_values_without_trailing_space() -> None:
    assert render_bold_kv_lines({"Notes": ""}) == "- **Notes**:"


def test_render_bold_kv_lines_rejects_duplicate_iterable_keys() -> None:
    items = [("Version", "3"), ("Version", "4")]

    with pytest.raises(ValueError, match="duplicate field key 'Version'"):
        render_bold_kv_lines(items)


def test_render_bold_kv_lines_rejects_multiline_values() -> None:
    with pytest.raises(ValueError, match="field values must be single-line"):
        render_bold_kv_lines({"Notes": "line one\nline two"})


def test_parse_and_render_round_trip() -> None:
    original = {"Version": "3", "Status": "ACTIVE", "Notes": ""}

    rendered = render_bold_kv_lines(original)

    assert parse_bold_kv_lines(rendered) == original
