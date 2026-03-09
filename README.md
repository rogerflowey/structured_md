# structured-markdown

Light-weight Python helpers for machine-managed sections inside readable Markdown documents.

This package is intentionally narrow. It supports a small set of deterministic string helpers for documents that mix human-written prose with machine-owned blocks.

## What It Can Do

- Find named sections delimited by HTML comment markers
- Require or replace those sections without rewriting the rest of the document
- List section names in document order
- Parse simple bold key/value bullet lists
- Render those field lists back in insertion order
- Fail fast on malformed documents instead of guessing

## What It Does Not Do

- Full Markdown parsing
- Markdown AST manipulation
- Nested machine-managed sections
- Multiline field values
- Schema validation for document-specific data
- File I/O, locking, or snapshot management

## Section Format

Sections use exact HTML comment markers:

```md
<!-- META:START -->
- **Version**: 3
- **Status**: ACTIVE
<!-- META:END -->
```

Section names:

- must match exactly
- are case-sensitive
- must start with an alphanumeric character
- may then contain letters, digits, `_`, and `-`

## Field Format

The supported field format is intentionally limited:

```md
- **Key**: value
```

Supported behavior:

- blank lines are ignored while parsing
- empty values are allowed
- insertion order is preserved

Rejected behavior:

- duplicate keys
- malformed bold markers
- multiline keys or values

## API

```python
from structured_markdown import (
    FieldParseError,
    SectionError,
    StructuredMarkdownError,
    find_section,
    has_section,
    list_sections,
    parse_bold_kv_lines,
    render_bold_kv_lines,
    replace_section,
    require_section,
)
```

### Section Helpers

- `find_section(text, name) -> str | None`
- `require_section(text, name) -> str`
- `replace_section(text, name, body) -> str`
- `has_section(text, name) -> bool`
- `list_sections(text) -> list[str]`

### Field Helpers

- `parse_bold_kv_lines(text) -> dict[str, str]`
- `render_bold_kv_lines(items) -> str`

### Exceptions

- `StructuredMarkdownError`
- `SectionError`
- `FieldParseError`

## Example

```python
from structured_markdown import (
    parse_bold_kv_lines,
    render_bold_kv_lines,
    replace_section,
    require_section,
)

document = """# Example

<!-- META:START -->
- **Version**: 3
- **Status**: ACTIVE
<!-- META:END -->

## Summary
Human-written text.
"""

meta_body = require_section(document, "META")
meta = parse_bold_kv_lines(meta_body)

meta["Version"] = "4"

new_meta_body = "\n" + render_bold_kv_lines(meta) + "\n"
updated_document = replace_section(document, "META", new_meta_body)
```

## Failure Model

The library is strict by design.

Section parsing raises `SectionError` for:

- missing required sections
- duplicate section names
- unmatched end markers
- mismatched start and end markers
- nested sections

Field parsing raises `FieldParseError` for:

- invalid field lines
- duplicate field keys
- parsed keys or values that violate the renderer's constraints

Rendering raises `ValueError` or `TypeError` for invalid keys or values.

## Development

Python 3.11+ is required.

Run tests with:

```bash
uv run --with pytest python -m pytest
```
