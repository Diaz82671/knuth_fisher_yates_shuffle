"""In-place Fisher-Yates shuffle with a pluggable random source.

The module exposes a single function, :func:`shuffle`, which mutates a
sequence in place.  The random source is any callable that accepts a
non-negative integer ``n`` and returns an integer in ``[0, n)``.  This
lets callers supply a deterministic source for testing or a faster
source for production without changing the algorithm.

Why a callable instead of a ``random.Random`` instance?  The algorithm
only ever needs ``randbelow``.  Accepting a callable keeps the interface
minimal and makes it trivial to plug in a fake in tests.  The default
source uses :func:`random.randrange`, which is unbiased for all ``n``.
"""

from __future__ import annotations

from typing import Callable, MutableSequence, TypeVar

import random

T = TypeVar("T")

RandomSource = Callable[[int], int]


def _default_random_source(n: int) -> int:
    """Return a uniformly random integer in ``[0, n)``.

    ``random.randrange`` is used rather than ``random.randint`` because
    the latter is inclusive on both ends and would require an extra
    arithmetic step, which is easy to get wrong.
    """
    if n <= 0:
        raise ValueError("n must be positive")
    return random.randrange(n)


def shuffle(
    seq: MutableSequence[T],
    random_source: RandomSource | None = None,
) -> None:
    """Shuffle ``seq`` in place using the Fisher-Yates algorithm.

    The algorithm walks from the end of the sequence to the start.  At
    each index ``i`` it picks an index ``j`` uniformly from ``[0, i]``
    and swaps ``seq[i]`` with ``seq[j]``.  Every permutation is equally
    likely; this is the unbiased variant sometimes called
    Fisher-Yates-Knuth.

    ``random_source`` must be a callable taking one positive integer
    ``n`` and returning an integer in ``[0, n)``.  When omitted, a
    source backed by :mod:`random` is used.

    The function returns ``None``.  It always mutates the input; it
    never returns a new sequence.  This is deliberate: an in-place
    shuffle avoids allocating a second list and matches the semantics
    of :func:`random.shuffle`.

    Raises ``ValueError`` if the sequence is not mutable (for example a
    ``tuple`` or ``str``) or if the random source returns an
    out-of-range value.  ``TypeError`` is raised if ``random_source``
    is not callable.
    """
    if random_source is None:
        random_source = _default_random_source
    elif not callable(random_source):
        raise TypeError("random_source must be callable")

    n = len(seq)
    if n < 2:
        return

    # A sequence that does not support item assignment will raise
    # TypeError on the first swap.  We do not pre-check with
    # isinstance(seq, MutableSequence) because that rejects some
    # duck-typed objects that do support assignment.
    for i in range(n - 1, 0, -1):
        j = random_source(i + 1)
        if not isinstance(j, int):
            raise TypeError(
                f"random_source returned {type(j).__name__}, expected int"
            )
        if j < 0 or j > i:
            raise ValueError(
                f"random_source returned {j}, expected value in [0, {i}]"
            )
        seq[i], seq[j] = seq[j], seq[i]
