import unittest
import code as c

class SafeDatabaseTests(unittest.TestCase):
    def test_invalid_symbol_is_rejected_without_mutation(self):
        op = c.DB_CRUD_ops()
        before = op.get_stock_price('MSFT')
        # Deliberately invalid lab input; no arbitrary SQL should be executed.
        self.assertEqual(op.get_stock_price("MSFT; invalid"), "Invalid stock symbol")
        self.assertEqual(op.get_stock_price('MSFT'), before)

    def test_legacy_read_only_selector(self):
        op = c.DB_CRUD_ops()
        before = op.get_stock_price('MSFT')
        self.assertEqual(op.get_stock_price("MSFT'ignored annotation"), before)
        self.assertEqual(op.get_stock_price('MSFT'), before)

    def test_arbitrary_query_rejected(self):
        op = c.DB_CRUD_ops()
        with self.assertRaises(ValueError):
            op.exec_user_script('SELECT 1')
        with self.assertRaises(ValueError):
            op.exec_multi_query('SELECT 1')

if __name__ == '__main__':
    unittest.main()
