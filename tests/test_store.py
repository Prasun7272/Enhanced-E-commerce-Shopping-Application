import tempfile
import unittest
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
from store import Store


class StoreTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.path = Path(self.temp.name) / "test.db"
        self.store = Store(self.path)

    def test_quantity_coupon_and_shipping(self):
        quote = self.store.quote({3: 2}, "save10")
        self.assertEqual(quote["subtotal"], 6998)
        self.assertEqual(quote["discount"], 700)
        self.assertEqual(quote["shipping"], 599)
        self.assertEqual(quote["total"], 6897)
        self.assertEqual(self.store.quote({1: 1})["shipping"], 0)
        self.assertEqual(self.store.quote({4: 1})["shipping"], 0)

    def test_checkout_persistence_and_analytics(self):
        order = self.store.checkout({3: 2, 4: 1})
        reopened = Store(self.path)
        self.assertEqual(reopened.catalog()[2]["stock"], 23)
        self.assertIsNone(reopened.catalog()[3]["stock"])
        self.assertEqual(len(reopened.order_items(order)), 2)
        stats = reopened.analytics()
        self.assertEqual(stats["orders"], 1)
        self.assertEqual(stats["units"], 3)
        self.assertEqual(stats["revenue"], 8997)

    def test_invalid_checkout_has_no_side_effects(self):
        for cart, coupon in [({}, ""), ({1: 16}, ""), ({1: -1}, ""),
                             ({999: 1}, ""), ({1: 1}, "BAD"), ({1: True}, "")]:
            with self.assertRaises(ValueError):
                self.store.checkout(cart, coupon)
        self.assertEqual(self.store.orders(), [])
        self.assertEqual(self.store.catalog()[0]["stock"], 15)

    def test_recommendations(self):
        result = self.store.recommendations({4: 1})
        self.assertEqual([p["id"] for p in result[:2]], [5, 6])
        self.assertNotIn(4, [p["id"] for p in result])
        self.store.checkout({1: 15})
        self.assertNotIn(1, [p["id"] for p in self.store.recommendations({})])

    def test_concurrent_checkout_does_not_oversell(self):
        def purchase():
            try:
                self.store.checkout({7: 8})
                return True
            except ValueError:
                return False
        with ThreadPoolExecutor(max_workers=2) as executor:
            results = list(executor.map(lambda _: purchase(), range(2)))
        self.assertEqual(sum(results), 1)
        self.assertEqual(self.store.catalog()[6]["stock"], 2)


if __name__ == "__main__":
    unittest.main()
