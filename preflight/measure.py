"""Measure the waste pre-flight targets: files read more than once, and searches
run more than once, in a session. These are the re-lookups the rule prevents, so
the count is a direct before/after signal.

Token cost depends on file sizes the transcript doesn't carry, so the token figure
is an explicit estimate (a flat average per redundant read), clearly labelled.
"""
from __future__ import annotations

from collections import Counter
from dataclasses import dataclass, field
from typing import Dict, List

from .transcript import _kind, _pattern_of, _path_of, records_from_claude_code_transcript, from_records  # noqa: F401

DEFAULT_AVG_TOKENS = 2000  # rough tokens per re-read of a file; override with --avg-tokens


@dataclass
class Measure:
    total_reads: int = 0
    unique_files: int = 0
    redundant_reads: int = 0
    files_multi: Dict[str, int] = field(default_factory=dict)   # path -> times read (>1)
    total_searches: int = 0
    unique_searches: int = 0
    repeated_searches: int = 0
    searches_multi: Dict[str, int] = field(default_factory=dict)

    def est_tokens(self, avg: int = DEFAULT_AVG_TOKENS) -> int:
        return self.redundant_reads * avg


def measure_records(records: List[Dict]) -> Measure:
    reads: Counter = Counter()
    searches: Counter = Counter()
    for rec in records:
        kind = _kind(rec.get("tool", ""))
        inp = rec.get("input") or {}
        if kind == "read":
            p = _path_of(inp)
            if p:
                reads[p] += 1
        elif kind == "search":
            q = _pattern_of(inp)
            if q:
                searches[q] += 1
    total_reads = sum(reads.values())
    total_searches = sum(searches.values())
    return Measure(
        total_reads=total_reads,
        unique_files=len(reads),
        redundant_reads=total_reads - len(reads),
        files_multi={p: c for p, c in reads.most_common() if c > 1},
        total_searches=total_searches,
        unique_searches=len(searches),
        repeated_searches=total_searches - len(searches),
        searches_multi={q: c for q, c in searches.most_common() if c > 1},
    )


def measure_transcript(path: str) -> Measure:
    return measure_records(records_from_claude_code_transcript(path))


def format_report(m: Measure, avg: int = DEFAULT_AVG_TOKENS) -> str:
    out = ["prompt-preflight measure (re-lookups pre-flight would prevent)",
           "=" * 60,
           f"file reads:   {m.total_reads} total, {m.unique_files} unique, "
           f"{m.redundant_reads} redundant",
           f"searches:     {m.total_searches} total, {m.unique_searches} unique, "
           f"{m.repeated_searches} repeated"]
    if m.files_multi:
        out.append("")
        out.append("files read more than once:")
        for p, c in list(m.files_multi.items())[:15]:
            out.append(f"  {c}x  {p}")
    if m.searches_multi:
        out.append("")
        out.append("searches run more than once:")
        for q, c in list(m.searches_multi.items())[:15]:
            out.append(f"  {c}x  {q}")
    out.append("")
    out.append(f"estimated wasted input: ~{m.est_tokens(avg):,} tokens "
               f"(at {avg:,}/re-read; an estimate, the transcript has no file sizes)")
    out.append("Pre-flight reuses already-read files, so these redundant reads go to zero.")
    return "\n".join(out)
