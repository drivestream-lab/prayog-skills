"""prayog stub: the spec's examples served as the stub (#219 spec-first); a gap answers 501, never invented."""
from __future__ import annotations

import unittest

from prayog.commands import stub

OPENAPI = {"openapi": "3.1.0", "paths": {"/rides/{id}/cancel": {"post": {
    "requestBody": {"content": {"application/json": {"examples": {
        "early": {"value": {"reason": "rider_changed_mind"}}, "late": {"value": {"reason": "too_late"}}}}}},
    "responses": {
        "200": {"content": {"application/json": {"examples": {
            "early": {"value": {"status": "cancelled", "cancel_reason": "rider_changed_mind"}}}}}},
        "409": {"content": {"application/json": {"examples": {"late": {"value": {"error": "ride_already_started"}}}}}},
    }}}, "/rides": {"get": {"responses": {"200": {"description": "no example"}}}}}}
ASYNCAPI = {"asyncapi": "3.0.0", "channels": {"rideEvents": {"address": "ride.events", "messages": {"cancelled": {
    "examples": [{"payload": {"ride": "r1", "status": "cancelled"}}]}}}}}


class Stub(unittest.TestCase):
    def test_a_named_request_example_gets_the_response_of_the_same_name(self):
        self.assertEqual(stub.answer(OPENAPI, "post", "/rides/r1/cancel", {"reason": "too_late"}),
                         (409, {"error": "ride_already_started"}))
        self.assertEqual(stub.answer(OPENAPI, "post", "/rides/r9/cancel?x=1", {"reason": "rider_changed_mind"}),
                         (200, {"status": "cancelled", "cancel_reason": "rider_changed_mind"}))

    def test_another_request_gets_the_lowest_success_example(self):
        self.assertEqual(stub.answer(OPENAPI, "post", "/rides/r1/cancel", {"reason": "other"})[0], 200)

    def test_a_gap_in_the_spec_is_a_501_never_an_invented_answer(self):
        self.assertEqual(stub.answer(OPENAPI, "get", "/rides", None)[0], 501)
        self.assertEqual(stub.answer(OPENAPI, "get", "/drivers", None)[0], 501)
        self.assertEqual(stub.answer(OPENAPI, "delete", "/rides/r1/cancel", None)[0], 501)

    def test_an_asyncapi_channel_serves_its_example_messages(self):
        self.assertEqual(stub.answer(ASYNCAPI, "get", "/ride.events", None), (200, [{"ride": "r1", "status": "cancelled"}]))
        self.assertEqual(stub.answer(ASYNCAPI, "get", "/driver.events", None)[0], 501)


if __name__ == "__main__":
    unittest.main()
