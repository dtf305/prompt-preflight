"""The pre-flight engine: lint a prompt and produce context to inject.

`augment()` is the whole product in one call: given the prompt text, a Manifest of
what the session already has, and the repo root, it returns an AugmentResult whose
`.context` is a short block for the agent to read before it acts, telling it what
it already has (so it does not re-read or re-search) and, gently, what the prompt
is missing. "Augment silently": it never blocks; it only adds context.

Structure only. The prompt text is inspected in-memory and discarded; it is never
stored, logged or returned.
"""
from __future__ import annotations

import os
import re
from dataclasses import dataclass, field
from typing import List, Optional

from .transcript import Manifest

# An imperative that signals a clear goal.
_GOAL = re.compile(r"\b(add|fix|implement|refactor|write|update|remove|delete|create|change|"
                   r"make|build|rename|move|split|merge|optimi[sz]e|document|test|wire|handle|"
                   r"support|migrate|replace|extract|inline|revert|debug|investigate|review|"
                   r"clean|speed|cap|parse|print|profile|benchmark|lint|validate|cache|disable|"
                   r"enable|rework|tidy|convert|port|bump|upgrade|downgrade|guard|silence|improve)\b", re.I)
# A reference to a concrete target: a path, a dotted/qualified name, a quoted token,
# a function-ish name with parens, a CamelCase identifier, or a snake_case identifier.
_PATHISH = re.compile(r"[\w./-]+\.[A-Za-z0-9]{1,8}\b|/[\w./-]+|\b[\w]+/[\w./-]+")
_SYMBOL = re.compile(r"`[^`]+`|\b[a-z_][a-z0-9_]*\([^)]*\)|\b[A-Z][a-zA-Z0-9]+[A-Z][a-zA-Z0-9]*\b|"
                     r"\b[a-z][a-z0-9]*_[a-z0-9_]+\b")
# A hint that "done" is defined: an expectation, a test, a concrete behaviour or output.
_DONE = re.compile(r"\b(so that|so (it|the|they|that|we|i)|should|must|expect|accept|acceptance|"
                   r"done when|pass(es|ing)?|green|returns?|handles?|without|instead of|no longer|"
                   r"ensure|tests?|prints?|outputs?|renders?|logs?|matches?|valid(ate|ates|ation)?|"
                   r"coverage|until|don'?t|doesn'?t|won'?t|\d{3})\b", re.I)

# Bare filename token (for resolving to a real repo path).
_BARE_FILE = re.compile(r"\b([\w-]+\.[A-Za-z0-9]{1,8})\b")

_SKIP_DIRS = {".git", "node_modules", ".venv", "venv", "__pycache__", "dist", "build",
              ".next", ".cache", "target", ".idea", ".mypy_cache", ".pytest_cache"}

MAX_LISTED = 40      # cap files/searches echoed back
MAX_RESOLVE = 12     # cap filename->path resolutions


@dataclass
class Lint:
    has_goal: bool
    has_target: bool
    has_done: bool

    @property
    def gaps(self) -> List[str]:
        out = []
        if not self.has_goal:
            out.append("no clear action verb (what should change?)")
        if not self.has_target:
            out.append("no target named (which file, function or symbol?)")
        if not self.has_done:
            out.append("no definition of done (what does success look like: a test, a behaviour?)")
        return out


@dataclass
class AugmentResult:
    context: str                         # the block to inject (may be "")
    lint: Lint
    reused_reads: int = 0
    reused_searches: int = 0
    resolved: List[str] = field(default_factory=list)

    @property
    def added(self) -> bool:
        return bool(self.context)


def lint_prompt(text: str) -> Lint:
    t = text or ""
    return Lint(has_goal=bool(_GOAL.search(t)),
                has_target=bool(_PATHISH.search(t) or _SYMBOL.search(t)),
                has_done=bool(_DONE.search(t)))


def _resolve_filenames(text: str, repo_root: str) -> List[str]:
    """Map bare filenames in the prompt to real repo paths, so the agent doesn't
    search for them. Returns 'name -> rel/path' strings."""
    names = []
    for m in _BARE_FILE.finditer(text or ""):
        n = m.group(1)
        if n not in names and "." in n:
            names.append(n)
    if not names or not repo_root or not os.path.isdir(repo_root):
        return []
    want = {n: [] for n in names}
    for dirpath, dirnames, filenames in os.walk(repo_root):
        dirnames[:] = [d for d in dirnames if d not in _SKIP_DIRS and not d.startswith(".")]
        for fn in filenames:
            if fn in want:
                rel = os.path.relpath(os.path.join(dirpath, fn), repo_root)
                want[fn].append(rel)
    out = []
    for n in names:
        hits = want.get(n) or []
        if 1 <= len(hits) <= 3:
            out.append(f"{n} -> " + ", ".join(sorted(hits)))
        if len(out) >= MAX_RESOLVE:
            break
    return out


def augment(prompt_text: str, manifest: Optional[Manifest] = None,
            repo_root: str = "") -> AugmentResult:
    manifest = manifest or Manifest()
    lint = lint_prompt(prompt_text or "")
    lines: List[str] = []

    have = bool(manifest.files_read or manifest.searches or manifest.files_edited)
    if have:
        lines.append("Context already gathered in this session. REUSE it: do not re-read these "
                     "files or re-run these searches unless you changed them:")
        if manifest.files_read:
            fr = manifest.files_read[:MAX_LISTED]
            more = len(manifest.files_read) - len(fr)
            lines.append("  Files already read: " + ", ".join(fr) + (f" (+{more} more)" if more > 0 else ""))
        if manifest.files_edited:
            fe = manifest.files_edited[:MAX_LISTED]
            lines.append("  Files already edited this session: " + ", ".join(fe))
        if manifest.searches:
            sr = manifest.searches[:MAX_LISTED]
            more = len(manifest.searches) - len(sr)
            lines.append("  Searches already run: " + ", ".join(sr) + (f" (+{more} more)" if more > 0 else ""))

    resolved = _resolve_filenames(prompt_text or "", repo_root)
    if resolved:
        lines.append("Files the request names, already located (open directly, don't search):")
        for r in resolved:
            lines.append("  " + r)

    gaps = lint.gaps
    if gaps:
        lines.append("Prompt check: the request is missing: " + "; ".join(gaps) + ". "
                     "Don't guess and don't ask an open question: state the specific task you'll do "
                     "(target + change + how you'll verify it) in one line and proceed unless corrected; "
                     "ask only if you can't form a specific interpretation.")

    context = ""
    if lines:
        context = "[prompt-preflight]\n" + "\n".join(lines)
    return AugmentResult(
        context=context,
        lint=lint,
        reused_reads=len(manifest.files_read),
        reused_searches=len(manifest.searches),
        resolved=resolved,
    )
