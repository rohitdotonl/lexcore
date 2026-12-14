import unittest

from builders.objects import samples
from lexcore import objects


class VerbObjects(unittest.TestCase):
    def test_object_passive_and_clause(self):
        verb = "1\tbreak\tbreak\tVERB\t_\t_\t0\troot"
        for dep, expected in [("obj", [True]), ("nsubj:pass", [True]), ("obl", [False]),
                              ("ccomp", []), ("xcomp", [])]:
            child = f"2\tit\tit\tPRON\t_\t_\t1\t{dep}"
            self.assertEqual([label for _, _, label in samples([verb, child])], expected)

    def choose(self, value, text="They break it.", gap=4, first=("intransitive",), legacy=False):
        model = [{}, {}, {}, {"1": value}]
        if legacy:
            model.pop()
        pairs = [({"tags": first, "contextScore": 20}, None),
                 ({"tags": ["transitive"], "contextScore": 20-gap}, None)]
        original = pairs[0]
        objects.refine(model, pairs, "break", text)
        return pairs[0] is not original

    def test_requires_strong_disagreement(self):
        self.assertTrue(self.choose(2.1))
        self.assertFalse(self.choose(-3))
        self.assertFalse(self.choose(1.9))
        self.assertFalse(self.choose(3, legacy=True))
        self.assertFalse(self.choose(3, gap=12))
        self.assertFalse(self.choose(3, first=()))
        self.assertFalse(self.choose(3, first=("transitive", "intransitive")))
        self.assertFalse(self.choose(3, text="They break it and break it again."))
