from django.test import TestCase
from django.urls import reverse


class HttpViewTests(TestCase):
    def test_calculator_page_renders(self):
        response = self.client.get(reverse("core:calculator"))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "HTTP Calculator")
        self.assertContains(response, reverse("core:add"))

    def test_calculator_operations(self):
        cases = (
            ("add", "2", "4", 6),
            ("sub", "8", "5", 3),
            ("mul", "3", "4", 12),
            ("div", "8", "2", 4),
            ("add", "-2.5", "0.75", -1.75),
            ("mul", "-1.2", "2.5", -3),
        )
        for operation, a, b, expected in cases:
            with self.subTest(operation=operation, a=a, b=b):
                response = self.client.get(
                    reverse(f"core:{operation}"),
                    {"a": a, "b": b},
                )

                self.assertEqual(response.status_code, 200)
                self.assertEqual(response.json()["operation"], operation)
                self.assertEqual(response.json()["a"], float(a) if "." in a else int(a))
                self.assertEqual(response.json()["b"], float(b) if "." in b else int(b))
                self.assertEqual(response.json()["result"], expected)

    def test_calculator_rejects_missing_and_invalid_params(self):
        for query in ({}, {"a": "2"}, {"a": "x", "b": "4"}):
            with self.subTest(query=query):
                response = self.client.get(reverse("core:add"), query)

                self.assertEqual(response.status_code, 400)
                self.assertIn("error", response.json())

    def test_division_by_zero_returns_bad_request(self):
        response = self.client.get(
            reverse("core:div"),
            {"a": "5", "b": "0"},
        )

        self.assertEqual(response.status_code, 400)
        self.assertIn("zero", response.json()["error"].lower())

    def test_index_returns_status_and_request_information(self):
        response = self.client.get(reverse("core:index"))

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response["Content-Type"], "application/json")
        self.assertEqual(response.json()["method"], "GET")

    def test_home_includes_reversed_endpoint_urls(self):
        response = self.client.get(reverse("core:home"))

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["detail_example"], "/items/42/")
        self.assertEqual(response.json()["events_url"], "/events/")

    def test_item_detail_supports_get_and_post(self):
        url = reverse("core:item-detail", kwargs={"item_id": 42})

        get_response = self.client.get(url)
        post_response = self.client.post(
            url,
            data='{"name": "Django"}',
            content_type="application/json",
        )

        self.assertEqual(get_response.json(), {"id": 42, "method": "GET"})
        self.assertEqual(post_response.status_code, 201)
        self.assertEqual(
            post_response.json(),
            {"id": 42, "received": {"name": "Django"}},
        )

    def test_item_detail_rejects_invalid_json(self):
        response = self.client.post(
            reverse("core:item-detail", kwargs={"item_id": 42}),
            data="{invalid",
            content_type="application/json",
        )

        self.assertEqual(response.status_code, 400)

    def test_sse_endpoint_returns_event_stream(self):
        response = self.client.get(reverse("core:sse-events"))

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response["Content-Type"], "text/event-stream")
        self.assertIn(
            b'event: connected\ndata: {"status": "connected"}\n\n',
            b"".join(response.streaming_content),
        )

    def test_echo_get_returns_query_parameters(self):
        response = self.client.get(reverse("core:echo"), {"name": "Django", "tag": ["one", "two"]})

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["payload"]["name"], "Django")
        self.assertEqual(response.json()["payload"]["tag"], ["one", "two"])

    def test_echo_post_accepts_json(self):
        response = self.client.post(
            reverse("core:echo"),
            data='{"name": "Django"}',
            content_type="application/json",
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["payload"], {"name": "Django"})

    def test_echo_post_rejects_invalid_json(self):
        response = self.client.post(
            reverse("core:echo"),
            data="{invalid",
            content_type="application/json",
        )

        self.assertEqual(response.status_code, 400)
