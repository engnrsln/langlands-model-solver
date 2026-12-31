import io
import unittest
from custom_response import read_custom


class CustomTests(unittest.TestCase):
    def test_stream(self):
        self.assertEqual(read_custom(io.BytesIO(
            b'{"response":"Hi","done":false}\n{"response":"!","done":true}\n')), "Hi!")

    def test_fail_closed(self):
        for value in [b'{}', b'{"error":"failure"}', b'{"response":"half","done":false}',
                      b'{"response":"ok"}\n{"error":"failure"}', b'{"text":42}']:
            with self.subTest(value=value), self.assertRaises(ValueError):
                read_custom(io.BytesIO(value))
        with self.assertRaises(ValueError):
            read_custom(io.BytesIO(b"1234"), limit=2)
