from django.test import TestCase

# Create your tests here.
import os
import json
import httpx
import redis
from django.conf import settings
from django.test import SimpleTestCase
from rest_framework_simplejwt.tokens import AccessToken


class GatewayE2ETests(SimpleTestCase):

    BASE_URL = "http://127.0.0.1:8000"

    @classmethod
    def setUpClass(cls):
        super().setUpClass()

        cls.results = []
        cls.http_client = httpx.Client(
            base_url=cls.BASE_URL,
            timeout=10.0
        )

        # Authenticate existing users
        viewer = cls.http_client.post(
            "/auth/token/",
            json={
                "username": "viewer_user",
                "password": os.environ["VIEWER_PASSWORD"]
            }
        )

        operator = cls.http_client.post(
            "/auth/token/",
            json={
                "username": "operator_user",
                "password": os.environ["OPERATOR_PASSWORD"]
            }
        )

        viewer.raise_for_status()
        operator.raise_for_status()

        cls.viewer_token = viewer.json()["access"]
        cls.operator_token = operator.json()["access"]

        cls.viewer_headers = {
            "Authorization": f"Bearer {cls.viewer_token}"
        }

        cls.operator_headers = {
            "Authorization": f"Bearer {cls.operator_token}"
        }

        print("\n" + "=" * 60)
        print("GATEWAY END-TO-END TESTS")
        print("=" * 60)

    @classmethod
    def tearDownClass(cls):

        print("\n\n" + "=" * 60)
        print("FINAL TEST SUMMARY")
        print("=" * 60)

        passed = sum(1 for result in cls.results if result["passed"])
        failed = len(cls.results) - passed

        print(f"Total Tests : {len(cls.results)}")
        print(f"Passed      : {passed}")
        print(f"Failed      : {failed}")

        print("=" * 60)

        cls.http_client.close()

        super().tearDownClass()

    # --------------------------------------------------
    # Helper: Format JSON
    # --------------------------------------------------

    @staticmethod
    def format_body(body):

        if not body:
            return "<empty>"

        try:
            return json.dumps(
                json.loads(body),
                indent=4,
                ensure_ascii=False
            )
        except (ValueError, TypeError):
            return body.decode("utf-8", errors="replace")

    # --------------------------------------------------
    # Helper: Print Request and Response
    # --------------------------------------------------

    def report(self, name, description, response,
               expected_status, checks=True, big_request_payload=False):

        request = response.request

        # Hide sensitive information
        request_headers = dict(request.headers)

        for header in ["authorization", "cookie", "proxy-authorization"]:
            if header in request_headers:
                request_headers[header] = "<REDACTED>"

        response_headers = dict(response.headers)

        for header in ["set-cookie"]:
            if header in response_headers:
                response_headers[header] = "<REDACTED>"

        passed = (response.status_code == expected_status and checks)

        cls_result = {
            "name": name,
            "passed": passed
        }

        self.__class__.results.append(cls_result)

        print("\n\n" + "=" * 60)
        print(f"TEST: {name}")
        print(f"DESCRIPTION: {description}")
        print(f"RESULT: {'PASS' if passed else 'FAIL'}")

        print("\n[REQUEST]")

        print(f"Method: {request.method}")
        print(f"URL: {request.url}")

        print("Headers:")

        for key, value in request_headers.items():
            print(f"  {key}: {value}")

        print("\nBody:")
        if big_request_payload:
            print('Big Request Payload:')
        else:
            print(self.format_body(request.content))

        print("\n[RESPONSE]")

        print(
            f"Status: {response.status_code} "
            f"{response.reason_phrase}"
        )

        print("Headers:")

        for key, value in response_headers.items():
            print(f"  {key}: {value}")

        print("\nBody:")
        print(self.format_body(response.content))

        print("\n[VALIDATION]")
        print(f"Expected Status: {expected_status}")
        print(f"Actual Status:   {response.status_code}")
        print(f"Result: {'PASS' if passed else 'FAIL'}")

        print("=" * 60)

        self.assertTrue(
            passed,
            f"{name} failed. Expected status: {expected_status}, "
            f"Actual status: {response.status_code}"
        )

    # --------------------------------------------------
    # 1. Missing JWT
    # --------------------------------------------------

    def test_01_missing_jwt(self):

        response = self.http_client.get(
            "/gateway/catalog/items/"
        )

        self.report(
            "Missing JWT",
            "Request without Authorization header must be rejected.",
            response,
            401
        )

    # --------------------------------------------------
    # 2. Invalid JWT
    # --------------------------------------------------

    def test_02_invalid_jwt(self):

        response = self.http_client.get(
            "/gateway/catalog/items/",
            headers={
                "Authorization": "Bearer invalid-token"
            }
        )

        self.report(
            "Invalid JWT",
            "Request with an invalid JWT must be rejected.",
            response,
            401
        )

    # --------------------------------------------------
    # 3. Viewer cannot access Operations
    # --------------------------------------------------

    def test_03_viewer_forbidden_operations(self):

        response = self.http_client.get(
            "/gateway/ops/jobs/",
            headers=self.viewer_headers
        )

        self.report(
            "Viewer cannot access Operations",
            "Viewer role must not have access to Operations service.",
            response,
            403
        )

    # --------------------------------------------------
    # 4. Viewer can access Catalog
    # --------------------------------------------------

    def test_04_viewer_catalog_access(self):

        response = self.http_client.get(
            "/gateway/catalog/items/",
            headers=self.viewer_headers
        )

        self.report(
            "Viewer Catalog Access",
            "Authenticated viewer must be able to access Catalog.",
            response,
            200
        )

    # --------------------------------------------------
    # 5. Operator can get Jobs
    # --------------------------------------------------

    def test_05_operator_get_jobs(self):

        response = self.http_client.get(
            "/gateway/ops/jobs/",
            headers=self.operator_headers
        )

        self.report(
            "Operator Get Jobs",
            "Operator must be able to retrieve Operations jobs.",
            response,
            200
        )

    # --------------------------------------------------
    # 6. Operator can create Job
    # --------------------------------------------------

    def test_06_operator_create_job(self):

        payload = {
            "name": "test-job",
            "description": "Created by Gateway E2E test"
        }

        response = self.http_client.post(
            "/gateway/ops/jobs/",
            headers=self.operator_headers,
            json=payload
        )

        body = response.json() if response.status_code == 201 else {}

        checks = (
            body.get("name") == payload["name"]
            and body.get("description") == payload["description"]
        )

        self.report(
            "Operator Create Job",
            "Operator must be able to create a job through Gateway.",
            response,
            201,
            checks=checks
        )

    # --------------------------------------------------
    # 7. Request forwarding
    # --------------------------------------------------

    def test_07_request_forwarding(self):

        payload = {
            "name": "echo-test",
            "description": "Testing request forwarding"
        }

        response = self.http_client.post(
            "/gateway/ops/test/echo/?source=test&limit=10",
            headers={
                **self.operator_headers,
                "Content-Type": "application/json"
            },
            json=payload
        )

        body = response.json() if response.status_code == 200 else {}

        checks = (
            body.get("method") == "POST"
            and body.get("path") == "/test/echo"
            and body.get("query") == {
                "source": "test",
                "limit": "10"
            }
            and body.get("body") == payload
            and "authorization" not in body.get("headers", {})
        )

        self.report(
            "Request Forwarding",
            "Gateway must correctly forward method, query string, "
            "JSON body and filter sensitive headers.",
            response,
            200,
            checks=checks
        )

    # --------------------------------------------------
    # 8. Unknown route
    # --------------------------------------------------

    def test_08_unknown_route(self):

        response = self.http_client.get(
            "/gateway/unknown/service/",
            headers=self.operator_headers
        )

        self.report(
            "Unknown Route",
            "Unknown service routes must return 404.",
            response,
            404
        )

    # --------------------------------------------------
    # 9. Request body larger than 1 MB
    # --------------------------------------------------

    def test_09_large_request_body(self):

        large_body = "A" * (1024 * 1024 + 1)

        response = self.http_client.post(
            "/gateway/ops/jobs/",
            headers={
                **self.operator_headers,
                "Content-Type": "application/json"
            },
            content=large_body
        )

        self.report(
            "Large Request Body",
            "Requests larger than 1 MB must be rejected.",
            response,
            413,
            big_request_payload=True
        )

    # --------------------------------------------------
    # 10. Unsupported HTTP method
    # --------------------------------------------------

    def test_10_unsupported_method(self):

        response = self.http_client.put(
            "/gateway/catalog/items/",
            headers=self.operator_headers,
            json={"test": "data"}
        )

        self.report(
            "Unsupported HTTP Method",
            "Unsupported methods must return 405.",
            response,
            405
        )

    # --------------------------------------------------
    # 11. Backend timeout
    # --------------------------------------------------

    def test_11_backend_timeout(self):

        response = self.http_client.get(
            "/gateway/ops/test/slow/",
            headers=self.operator_headers
        )

        self.report(
            "Backend Timeout",
            "Slow backend requests must return 504.",
            response,
            504
        )

    # --------------------------------------------------
    # 12. Rate limiting
    # --------------------------------------------------

    def test_z_rate_limiting(self):

        token = AccessToken(self.viewer_token)
        user_id = token["user_id"]

        redis_client = redis.Redis.from_url(
            settings.REDIS_URL,
            decode_responses=True
        )

        key = f"rate_limit:{user_id}:catalog"

        # Reset the previous rate limit counter
        redis_client.delete(key)

        try:

            statuses = []

            # Send 30 allowed requests
            for _ in range(30):

                response = self.http_client.get(
                    "/gateway/catalog/items/",
                    headers=self.viewer_headers
                )

                statuses.append(response.status_code)

            # Send the 31st request
            response = self.http_client.get(
                "/gateway/catalog/items/",
                headers={
                    **self.viewer_headers,
                    "X-Forwarded-For": "1.2.3.4"
                }
            )

            checks = (
                all(status == 200 for status in statuses)
                and "Retry-After" in response.headers
            )

            self.report(
                "Rate Limiting",
                "The first 30 requests must succeed and the 31st "
                "request must return 429, even with a forged "
                "X-Forwarded-For header.",
                response,
                429,
                checks=checks
            )

        finally:
            redis_client.delete(key)
            redis_client.close()