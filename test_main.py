import unittest

from main import app


class ChaoServiceTests(unittest.TestCase):
    def setUp(self):
        app.config["TESTING"] = True
        self.client = app.test_client()

    def test_chao_endpoint(self):
        response = self.client.get("/chao")

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.get_data(as_text=True), "chao")

    def test_live_endpoint(self):
        response = self.client.get("/live")

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.get_data(as_text=True), "ok")


if __name__ == "__main__":
    unittest.main()
