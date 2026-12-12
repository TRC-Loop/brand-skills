"""tokenizer for svg path data, shared by lint.py and optimize.py."""
import re

ARITY = {"M": 2, "L": 2, "H": 1, "V": 1, "C": 6, "S": 4, "Q": 4, "T": 2, "A": 7, "Z": 0}
ARC_FLAG_SLOTS = (3, 4)
NUMBER = re.compile(r"[-+]?(?:\d*\.\d+|\d+\.?)(?:[eE][-+]?\d+)?")
FLAG = re.compile(r"[01]")
SEPARATOR = re.compile(r"[\s,]*")


class PathError(ValueError):
    """raised when path data cannot be parsed."""


def _read_args(d, i, cmd):
    """read one argument group for cmd starting at index i."""
    args = []
    for slot in range(ARITY[cmd.upper()]):
        i = SEPARATOR.match(d, i).end()
        is_flag = cmd in "Aa" and slot in ARC_FLAG_SLOTS
        match = (FLAG if is_flag else NUMBER).match(d, i)
        if not match:
            raise PathError(f"bad path data near offset {i}: {d[max(0, i - 8):i + 8]!r}")
        args.append(float(match.group()))
        i = match.end()
    return args, i


def tokenize(d):
    """split path data into (command, args) tuples, one per command instance."""
    out, i, cmd = [], 0, None
    while True:
        i = SEPARATOR.match(d, i).end()
        if i >= len(d):
            return out
        ch = d[i]
        if ch.isalpha():
            if ch.upper() not in ARITY:
                raise PathError(f"unknown path command {ch!r}")
            cmd, i = ch, i + 1
            if ch in "Zz":
                out.append((ch, []))
            continue
        if cmd is None or cmd in "Zz":
            raise PathError(f"number without a command near offset {i}")
        args, i = _read_args(d, i, cmd)
        out.append((cmd, args))
        # extra coordinate pairs after a moveto are implicit linetos
        cmd = {"M": "L", "m": "l"}.get(cmd, cmd)
