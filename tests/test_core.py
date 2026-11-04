import unittest

from knuth_fisher_yates_shuffle import shuffle


class FakeRandom:
    """Deterministic random source for tests.

    The source returns values from a fixed list, cycling if necessary.
    This makes the shuffle reproducible without depending on the
    standard library's random number generator.
    """

    def __init__(self, values):
        self._values = list(values)
        self._index = 0

    def __call__(self, n):
        if not self._values:
            raise AssertionError("FakeRandom exhausted")
        value = self._values[self._index % len(self._values)]
        self._index += 1
        if value < 0 or value >= n:
            raise AssertionError(
                f"FakeRandom produced {value} for n={n}"
            )
        return value


class ShuffleTests(unittest.TestCase):
    def test_empty_sequence(self):
        seq = []
        shuffle(seq, FakeRandom([]))
        self.assertEqual(seq, [])

    def test_single_element(self):
        seq = [42]
        shuffle(seq, FakeRandom([]))
        self.assertEqual(seq, [42])

    def test_two_elements_swap(self):
        seq = [1, 2]
        shuffle(seq, FakeRandom([0]))
        self.assertEqual(seq, [2, 1])

    def test_two_elements_no_swap(self):
        seq = [1, 2]
        shuffle(seq, FakeRandom([1]))
        self.assertEqual(seq, [1, 2])

    def test_known_permutation(self):
        # For [a, b, c, d] with i=3,2,1 and j=0,1,1:
        # i=3, j=0 -> [d, b, c, a]
        # i=2, j=1 -> [d, c, b, a]
        # i=1, j=1 -> [d, c, b, a]
        seq = ["a", "b", "c", "d"]
        shuffle(seq, FakeRandom([0, 1, 1]))
        self.assertEqual(seq, ["d", "c", "b", "a"])

    def test_in_place_mutation(self):
        seq = [1, 2, 3]
        result = shuffle(seq, FakeRandom([0, 0]))
        self.assertIsNone(result)
        self.assertEqual(seq, [2, 3, 1])

    def test_default_source_is_used(self):
        seq = [1, 2, 3, 4, 5]
        shuffle(seq)
        self.assertEqual(sorted(seq), [1, 2, 3, 4, 5])

    def test_random_source_out_of_range(self):
        seq = [1, 2, 3]
        with self.assertRaises(ValueError):
            shuffle(seq, lambda n: n)

    def test_random_source_negative(self):
        seq = [1, 2, 3]
        with self.assertRaises(ValueError):
            shuffle(seq, lambda n: -1)

    def test_random_source_not_callable(self):
        seq = [1, 2, 3]
        with self.assertRaises(TypeError):
            shuffle(seq, 42)

    def test_random_source_returns_non_int(self):
        seq = [1, 2, 3]
        with self.assertRaises(TypeError):
            shuffle(seq, lambda n: 0.5)

    def test_immutable_sequence_raises(self):
        seq = (1, 2, 3)
        with self.assertRaises(TypeError):
            shuffle(seq, FakeRandom([0, 0]))

    def test_duck_typed_sequence(self):
        class Box:
            def __init__(self, items):
                self._items = list(items)

            def __len__(self):
                return len(self._items)

            def __getitem__(self, index):
                return self._items[index]

            def __setitem__(self, index, value):
                self._items[index] = value

        box = Box([1, 2, 3])
        shuffle(box, FakeRandom([0, 0]))
        self.assertEqual(box._items, [2, 3, 1])


if __name__ == "__main__":
    unittest.main()
