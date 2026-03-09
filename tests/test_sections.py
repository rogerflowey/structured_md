from __future__ import annotations

import pytest

from structured_markdown import (
    SectionError,
    find_section,
    has_section,
    list_sections,
    replace_section,
    require_section,
)


def test_find_section_returns_raw_body() -> None:
    text = (
        "# Title\n\n"
        "<!-- META:START -->\n"
        "- **Version**: 3\n"
        "<!-- META:END -->\n"
    )

    assert find_section(text, "META") == "\n- **Version**: 3\n"


def test_require_section_raises_for_missing_section() -> None:
    with pytest.raises(SectionError, match="required section 'META' not found"):
        require_section("# Title\n", "META")


def test_has_section_and_list_sections_follow_document_order() -> None:
    text = (
        "<!-- META:START -->alpha<!-- META:END -->\n"
        "<!-- ITEMS:START -->beta<!-- ITEMS:END -->\n"
    )

    assert has_section(text, "META") is True
    assert has_section(text, "MISSING") is False
    assert list_sections(text) == ["META", "ITEMS"]


def test_replace_section_preserves_surrounding_document() -> None:
    text = (
        "before\n"
        "<!-- META:START -->\n"
        "old\n"
        "<!-- META:END -->\n"
        "after\n"
    )

    replaced = replace_section(text, "META", "\nnew\n")

    assert replaced == (
        "before\n"
        "<!-- META:START -->\n"
        "new\n"
        "<!-- META:END -->\n"
        "after\n"
    )


def test_replace_section_raises_for_missing_section() -> None:
    with pytest.raises(SectionError, match="cannot replace missing section 'META'"):
        replace_section("# Title\n", "META", "body")


def test_duplicate_sections_raise() -> None:
    text = (
        "<!-- META:START -->one<!-- META:END -->\n"
        "<!-- META:START -->two<!-- META:END -->\n"
    )

    with pytest.raises(SectionError, match="duplicate section 'META' found"):
        list_sections(text)


def test_unmatched_end_marker_raises() -> None:
    text = "<!-- META:END -->"

    with pytest.raises(
        SectionError,
        match="end marker for section 'META' appears without a matching start marker",
    ):
        list_sections(text)


def test_missing_end_marker_raises() -> None:
    text = "<!-- META:START -->"

    with pytest.raises(SectionError, match="section 'META' is missing an end marker"):
        list_sections(text)


def test_mismatched_end_marker_raises() -> None:
    text = "<!-- META:START -->x<!-- ITEMS:END -->"

    with pytest.raises(
        SectionError,
        match="end marker for section 'ITEMS' does not match open section 'META'",
    ):
        list_sections(text)


def test_nested_sections_raise() -> None:
    text = (
        "<!-- META:START -->\n"
        "<!-- ITEMS:START -->\n"
        "<!-- ITEMS:END -->\n"
        "<!-- META:END -->\n"
    )

    with pytest.raises(
        SectionError,
        match="nested sections are not supported: section 'META' contains a start marker for 'ITEMS'",
    ):
        list_sections(text)


def test_invalid_section_name_raises() -> None:
    with pytest.raises(ValueError, match="section name must start with an alphanumeric"):
        find_section("", "not valid")
