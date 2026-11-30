"""Read a session transcript into a Manifest of what the agent already has.

Supports the Claude Code transcript (JSONL, one event per line, tool_use blocks
inside assistant messages). Other tools can build a Manifest directly, or dump a
small JSON list of {tool, input} records that `from_records` understands.

Only tool *names and file paths / search patterns* are read, never prompt or
file content. Nothing is written or sent anywhere.
"""
from __future__ import annotations

import json
from dataclasses import dataclass, field
from typing import Dict, List, Set

# Tool-name groups, matched case-insensitively against the suffix of the tool
# name (so "Read", "mcp__x__read_file", "fs_read" all count as a read).
READ_TOOLS = ("read", "read_file", "readfile", "view", "cat", "open_file")
SEARCH_TOOLS = ("grep", "glob", "search", "find", "ripgrep", "codebase_search", "file_search")
EDIT_TOOLS = ("edit", "write", "str_replace", "apply_patch", "create_file", "multiedit", "notebookedit")


def _kind(tool: str) -> str:
    t = (tool or "").lower()
    for grp, name in ((READ_TOOLS, "read"), (SEARCH_TOOLS, "search"), (EDIT_TOOLS, "edit")):
        if any(t == g or t.endswith("__" + g) or t.endswith("_" + g) or t == g for g in grp):
            return name
    # loose contains match as a fallback (covers vendor-prefixed names)
    for grp, name in ((READ_TOOLS, "read"), (SEARCH_TOOLS, "search"), (EDIT_TOOLS, "edit")):
        if any(g in t for g in grp):
            return name
    return ""


def _path_of(inp: Dict) -> str:
    if not isinstance(inp, dict):
        return ""
    for k in ("file_path", "path", "filename", "file", "target_file", "notebook_path", "absolute_path"):
        v = inp.get(k)
        if isinstance(v, str) and v.strip():
            return v.strip()
    return ""


def _pattern_of(inp: Dict) -> str:
    if not isinstance(inp, dict):
        return ""
    for k in ("pattern", "query", "regex", "search", "q"):
        v = inp.get(k)
        if isinstance(v, str) and v.strip():
            return v.strip()
    return ""


@dataclass
class Manifest:
    files_read: List[str] = field(default_factory=list)
    files_edited: List[str] = field(default_factory=list)
    searches: List[str] = field(default_factory=list)

    def is_empty(self) -> bool:
        return not (self.files_read or self.files_edited or self.searches)


def _dedupe(seq: List[str]) -> List[str]:
    seen: Set[str] = set()
    out: List[str] = []
    for x in seq:
        if x and x not in seen:
            seen.add(x)
            out.append(x)
    return out


def from_records(records: List[Dict]) -> Manifest:
    """records: [{"tool": <name>, "input": {...}}, ...] in call order."""
    reads: List[str] = []
    edits: List[str] = []
    searches: List[str] = []
    for rec in records:
        kind = _kind(rec.get("tool", ""))
        inp = rec.get("input") or {}
        if kind == "read":
            p = _path_of(inp)
            if p:
                reads.append(p)
        elif kind == "edit":
            p = _path_of(inp)
            if p:
                edits.append(p)
        elif kind == "search":
            q = _pattern_of(inp)
            if q:
                searches.append(q)
    return Manifest(files_read=_dedupe(reads), files_edited=_dedupe(edits), searches=_dedupe(searches))


def _iter_tool_uses(obj) -> List[Dict]:
    """Pull tool_use blocks out of one Claude Code transcript line (nested shapes)."""
    out: List[Dict] = []
    msg = obj.get("message") if isinstance(obj, dict) else None
    content = (msg or {}).get("content") if isinstance(msg, dict) else None
    if isinstance(content, list):
        for block in content:
            if isinstance(block, dict) and block.get("type") == "tool_use":
                out.append({"tool": block.get("name", ""), "input": block.get("input") or {}})
    return out


def records_from_claude_code_transcript(path: str, max_lines: int = 20000) -> List[Dict]:
    """The raw {tool, input} records in call order (with duplicates kept)."""
    records: List[Dict] = []
    try:
        with open(path, encoding="utf-8") as fh:
            for i, line in enumerate(fh):
                if i >= max_lines:
                    break
                line = line.strip()
                if not line:
                    continue
                try:
                    obj = json.loads(line)
                except ValueError:
                    continue
                records.extend(_iter_tool_uses(obj))
    except OSError:
        return []
    return records


def from_claude_code_transcript(path: str, max_lines: int = 20000) -> Manifest:
    return from_records(records_from_claude_code_transcript(path, max_lines))
