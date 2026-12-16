"""Domain-specific frontmatter blocks, generated from domains/*.yml into the finding schema.

Each domain may have one optional block named after it (`fields` in its YAML, default the
slug). `astronomy` and `mathematics` have hand-written shapes in schema/finding.schema.json;
every other block is a free object. A block is only allowed when the finding's domain matches.
The same function serves check.py (at run time) and verifiers/sync_schema.py (the published
file), so both always accept the same frontmatter.
"""

from __future__ import annotations

import copy

MARK = "generated from domains/"


def _generated(node: dict) -> bool:
    return str(node.get("$comment", "")).startswith(MARK)


def with_domain_blocks(schema: dict, domains: dict) -> dict:
    schema = copy.deepcopy(schema)
    props = schema["properties"]
    for key in [k for k, v in props.items() if isinstance(v, dict) and _generated(v)]:
        del props[key]
    rules = [r for r in schema.get("allOf", []) if not _generated(r)]
    for slug in sorted(domains):
        block = domains[slug].get("fields") or slug
        if block not in props:
            props[block] = {
                "type": "object",
                "description": f"Optional free block for domain '{slug}', checked by its verifier if any.",
                "$comment": f"{MARK}{slug}.yml by verifiers/sync_schema.py",
            }
        rules.append({
            "$comment": f"{MARK}{slug}.yml by verifiers/sync_schema.py",
            "if": {"required": [block]},
            "then": {"properties": {"domain": {
                "const": slug,
                "description": f"The '{block}' block is only allowed in findings with domain: {slug}.",
            }}},
        })
    schema["allOf"] = rules
    return schema
