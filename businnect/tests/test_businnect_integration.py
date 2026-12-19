import os
import unittest

from businnect import Businnect


class Integration(unittest.TestCase):
    @unittest.skipUnless(os.environ.get("BUSINNECT_TEST_TOKEN"), "BUSINNECT_TEST_TOKEN not set")
    def test_live_smoke_read_only(self):
        self.assertTrue(Businnect(os.environ["BUSINNECT_TEST_TOKEN"]).account.me().username)


if __name__ == "__main__":
    unittest.main()
