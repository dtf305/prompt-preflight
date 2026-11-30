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

from .core import augment
from .transcript import Manifest, from_claude_code_transcript, from_records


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
    args = ap.parse_args(argv)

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
