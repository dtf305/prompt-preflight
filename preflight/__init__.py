"""prompt-preflight: a write-time check that makes a prompt correct and stops the
AI tool from re-looking-up things it already has.

Local, standard-library only, zero egress. It reads the *structure* of a prompt
and the session transcript (which files were already read, which searches already
ran) and returns context to inject so the agent reuses what it has. It never
stores or transmits the prompt text.
"""
__version__ = "0.1.0"
