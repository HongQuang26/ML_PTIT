import unittest

from analyze_high_price import quantile, summarize


class HighPriceAnalysisTest(unittest.TestCase):
    def test_group_boundaries_and_error_sign(self):
        rows = [{'actual': value, 'predicted': value - 1, 'covered': value < 4}
                for value in (1, 2, 3, 4)]
        self.assertEqual(quantile([1, 2, 3, 4], .25), 1.75)
        _, groups = summarize(rows, 'actual')
        self.assertEqual([group['n'] for group in groups], [1, 1, 1, 1])
        self.assertTrue(all(group['bias'] == -1 for group in groups))
        self.assertEqual(groups[-1]['coverage'], 0)

    def test_tied_values_are_not_split(self):
        rows = [{'actual': 5, 'predicted': 5, 'covered': True} for _ in range(4)]
        _, groups = summarize(rows, 'actual')
        self.assertEqual(groups[0]['n'], 4)
        self.assertEqual(groups[1:], [None, None, None])


if __name__ == '__main__':
    unittest.main()
