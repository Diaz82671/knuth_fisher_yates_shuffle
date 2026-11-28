# knuth_fisher_yates_shuffle

Perform unbiased in-place shuffling of a sequence using the Fisher-Yates
algorithm with a pluggable random source.

## Usage

```python
from knuth_fisher_yates_shuffle import shuffle

data = [1, 2, 3, 4, 5]
shuffle(data)
# data is now a random permutation of the original list
```

To make the shuffle deterministic, pass a callable that takes a positive
integer ``n`` and returns an integer in ``[0, n)``:

```python
from knuth_fisher_yates_shuffle import shuffle

values = ["a", "b", "c"]
shuffle(values, lambda n: 0)
# values is now ["c", "b", "a"]
```

The only exported name is ``shuffle``.

## Why this library exists

The standard library's :func:`random.shuffle` is fine when you want the
default random source, but it does not let you inject a deterministic
source without monkey-patching the module.  This library isolates the
Fisher-Yates algorithm and accepts a random source as a parameter.  The
trade-off is a slightly larger API surface: callers who want the default
behaviour pass nothing, while callers who need reproducibility pass a
function.

## The awkward edge

The function always mutates its argument.  If you pass an immutable
sequence such as a tuple or a string, the first swap raises
``TypeError``.  This is intentional: an in-place shuffle has no way to
return a new sequence without changing the function's contract, and
silently copying would surprise callers who expect the original object
to be modified.

## Performance

The window keeps a bounded buffer, so `push` is constant time and memory does not
grow with the length of the stream. `peak` and `trough` are linear in the window
size, which is the trade that keeps `push` cheap.

## Design notes

The window stores values eagerly rather than keeping running aggregates. Running
sums drift with floating point over long streams, and recomputing from a small
buffer is cheap enough that the drift is not worth the speed.

