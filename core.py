"""Core logic: cryptographically secure generation and a simple strength estimate."""
import math
import secrets
import string

LOWER = string.ascii_lowercase
UPPER = string.ascii_uppercase
DIGITS = string.digits
SYMBOLS = "!@#$%^&*()-_=+[]{};:,.?"

MIN_LENGTH = 12
MAX_LENGTH = 128


def generate(length: int = 16, use_symbols: bool = True) -> str:
    """Return a random string containing at least one character of every selected class.

    Uses the `secrets` module (OS-level CSPRNG), never `random`.
    """
    if not MIN_LENGTH <= length <= MAX_LENGTH:
        raise ValueError(f"length must be between {MIN_LENGTH} and {MAX_LENGTH}")
    pools = [LOWER, UPPER, DIGITS]
    if use_symbols:
        pools.append(SYMBOLS)
    chars = [secrets.choice(pool) for pool in pools]  # guarantee one of each class
    alphabet = "".join(pools)
    chars += [secrets.choice(alphabet) for _ in range(length - len(chars))]
    secrets.SystemRandom().shuffle(chars)  # so the guaranteed characters are not always first
    return "".join(chars)


def entropy_bits(candidate: str) -> float:
    """Rough entropy estimate: length * log2(size of the character pool used)."""
    if not candidate:
        return 0.0
    pool = 0
    if any(c in LOWER for c in candidate):
        pool += len(LOWER)
    if any(c in UPPER for c in candidate):
        pool += len(UPPER)
    if any(c in DIGITS for c in candidate):
        pool += len(DIGITS)
    if any(c in SYMBOLS for c in candidate):
        pool += len(SYMBOLS)
    if any(c not in LOWER + UPPER + DIGITS + SYMBOLS for c in candidate):
        pool += 32  # any other character (space, accents, ...): count a modest extra pool
    return len(candidate) * math.log2(pool)


def rate(candidate: str) -> str:
    """Translate the entropy estimate into a human label."""
    bits = entropy_bits(candidate)
    if bits < 28:
        return "very weak"
    if bits < 36:
        return "weak"
    if bits < 60:
        return "fair"
    if bits < 80:
        return "strong"
    return "very strong"
