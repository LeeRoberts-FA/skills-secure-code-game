import unittest
from code import app

class SafeRendering(unittest.TestCase):
    def test_untrusted_text_not_interpreted_as_html(self):
        with app.test_client() as client:
            result = client.post('/', data={'planet': '&lt;example&gt;'})
            self.assertIn(b'&amp;lt;example&amp;gt;', result.data)
            self.assertNotIn(b'.innerHTML', result.data)

if __name__ == '__main__':
    unittest.main()
