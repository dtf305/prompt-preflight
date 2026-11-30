"""Shared CLI used by every surface.

    preflight --prompt-file - [--transcript PATH] [--records PATH] [--repo DIR] [--json]

Reads the prompt from a file or stdin, builds a Manifest from a Claude Code
transcript (or a JSON records file, or none), and prints the context block to
inject on stdout. With --json it prints {"context": "...", "gaps": [...]}.

No network, no writes, prompt text never stored.
"""
from __future__ import annotations

import argparse
import json
import sys
from typing import Optional

try:
    from .core import augment
    from .transcript import Manifest, from_claude_code_transcript, from_records
    from .rule import BASE_RULE, CHAT_RULE, personalize
    from .templates import get as template_get, listing as template_listing
    from .measure import measure_records, measure_transcript, format_report
except ImportError:  # run directly as `python3 preflight/cli.py`
    import os
    sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    from preflight.core import augment
    from preflight.transcript import Manifest, from_claude_code_transcript, from_records
    from preflight.rule import BASE_RULE, CHAT_RULE, personalize
    from preflight.templates import get as template_get, listing as template_listing
    from preflight.measure import measure_records, measure_transcript, format_report

# A fixed scenario for `--self-check`: a session that already read some files,
# edited one, and ran two searches.
_DEMO_MANIFEST = Manifest(
    files_read=["app/server.py", "app/db.py", "app/auth.py"],
    files_edited=["app/server.py"],
    searches=["TenantAuth", "def login"],
)
_DEMO = [
    ("Follow-up naming a file already read (reuse fires)", _DEMO_MANIFEST,
     "now add a /health endpoint to server.py"),
    ("Vague request, no target or done (reuse + all gaps flagged)", _DEMO_MANIFEST,
     "fix it"),
    ("Complete request, fresh session (nothing to add, silent)", Manifest(),
     "Fix the retry in `providers.py` so a 500 is retried and the test passes."),
]


def self_check() -> str:
    out = ["prompt-preflight self-check", "=" * 64,
           "Simulated context the agent already has in the first two cases:",
           f"  files read:   {', '.join(_DEMO_MANIFEST.files_read)}",
           f"  files edited: {', '.join(_DEMO_MANIFEST.files_edited)}",
           f"  searches run: {', '.join(_DEMO_MANIFEST.searches)}", ""]
    for label, manifest, prompt in _DEMO:
        res = augment(prompt, manifest, "")
        out.append(f"--- {label}")
        out.append(f"PROMPT:   {prompt}")
        if res.added:
            out.append("INJECTED:")
            out.extend("  " + ln for ln in res.context.splitlines())
        else:
            out.append("INJECTED: (nothing: request is complete and no context to reuse)")
        out.append("")
    out.append("If you see the REUSE block in the first two cases and nothing in the third, "
               "the engine is working.")
    return "\n".join(out)


def _load_manifest(args) -> Manifest:
    if args.transcript:
        return from_claude_code_transcript(args.transcript)
    if args.records:
        try:
            with open(args.records, encoding="utf-8") as fh:
                return from_records(json.load(fh))
        except (OSError, ValueError):
            return Manifest()
    return Manifest()


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(prog="preflight", description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--prompt-file", default="-", help="file with the prompt text, or - for stdin")
    ap.add_argument("--transcript", help="Claude Code session transcript (JSONL)")
    ap.add_argument("--records", help="JSON array of {tool, input} records (other tools)")
    ap.add_argument("--repo", default="", help="repo root, to resolve named files to real paths")
    ap.add_argument("--json", action="store_true", help="emit JSON instead of plain text")
    ap.add_argument("--self-check", action="store_true",
                    help="run built-in scenarios and print the context that would be injected, then exit")
    ap.add_argument("--rule", action="store_true",
                    help="print the canonical pre-flight rule text (for steering / rules / instructions) and exit")
    ap.add_argument("--chat", action="store_true", help="with --rule: the chat-assistant variant (ChatGPT/Grok)")
    ap.add_argument("--profile", dest="profile_json",
                    help="with --rule: a JSON object of weak-spot flags (from the audit) to personalise the rule")
    ap.add_argument("--template", metavar="TYPE",
                    help="print a task-type prompt skeleton (bugfix/feature/refactor/debug/test/review/perf), "
                         "or 'list' to see them")
    ap.add_argument("--measure", action="store_true",
                    help="count the re-reads and repeated searches in --transcript / --records (what pre-flight prevents)")
    ap.add_argument("--avg-tokens", type=int, default=2000, help="with --measure: tokens per re-read for the estimate")
    args = ap.parse_args(argv)

    if args.template:
        if args.template == "list":
            print("task-type prompt skeletons:\n" + template_listing())
        elif template_get(args.template):
            print(template_get(args.template))
        else:
            print(f"unknown template '{args.template}'. Options:\n" + template_listing(), file=sys.stderr)
            return 2
        return 0

    if args.measure:
        if args.transcript:
            m = measure_transcript(args.transcript)
        elif args.records:
            try:
                with open(args.records, encoding="utf-8") as fh:
                    m = measure_records(json.load(fh))
            except (OSError, ValueError) as e:
                print(f"could not read records: {e}", file=sys.stderr)
                return 1
        else:
            print("--measure needs --transcript PATH or --records PATH", file=sys.stderr)
            return 2
        print(format_report(m, args.avg_tokens))
        return 0

    if args.self_check:
        print(self_check())
        return 0

    if args.rule:
        profile = {}
        if args.profile_json:
            try:
                with open(args.profile_json, encoding="utf-8") as fh:
                    profile = json.load(fh)
            except (OSError, ValueError) as e:
                print(f"could not read profile: {e}", file=sys.stderr)
                return 1
        if profile:
            print(personalize(profile, chat=args.chat))
        else:
            print(CHAT_RULE if args.chat else BASE_RULE)
        return 0

    if args.prompt_file == "-":
        prompt = sys.stdin.read()
    else:
        try:
            with open(args.prompt_file, encoding="utf-8") as fh:
                prompt = fh.read()
        except OSError as e:
            print(f"could not read prompt: {e}", file=sys.stderr)
            return 1

    res = augment(prompt, _load_manifest(args), args.repo)
    if args.json:
        print(json.dumps({"context": res.context, "gaps": res.lint.gaps,
                          "reused_reads": res.reused_reads, "reused_searches": res.reused_searches,
                          "resolved": res.resolved}))
    else:
        sys.stdout.write(res.context)
        if res.context and not res.context.endswith("\n"):
            sys.stdout.write("\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
