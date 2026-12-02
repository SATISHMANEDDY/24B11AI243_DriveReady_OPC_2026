import unittest
from unittest.mock import patch

from agents import BookingDetails, operations
from team import (
    remember,
    route_sales,
    route_supervisor,
    after_approval,
    team
)
from tools import get_price


class TestTechGearV3(unittest.TestCase):

    def test_price_calculation(self):
        result = get_price.invoke({
            "item": "camera",
            "days": 3,
            "quantity": 2
        })
        self.assertIn("4800", result)

    def test_booking_details(self):
        booking = BookingDetails(
            name="Rahul",
            item="camera",
            days=3,
            quantity=2
        )
        self.assertEqual(booking.quantity, 2)

    def test_invalid_duration(self):
        with self.assertRaises(ValueError):
            BookingDetails(days=0)

    def test_sales_routing(self):
        self.assertEqual(
            route_supervisor({"next": "sales"}),
            "sales"
        )

    def test_marketing_routing(self):
        self.assertEqual(
            route_supervisor({"next": "marketing"}),
            "marketing"
        )

    def test_booking_approval_routing(self):
        result = route_sales({
            "next": "owner_approval",
            "booking": {"item": "camera"}
        })
        self.assertEqual(result, "owner_approval")

    def test_approved_booking(self):
        self.assertEqual(
            after_approval({"approved": True}),
            "operations"
        )

    def test_declined_booking(self):
        self.assertEqual(
            after_approval({"approved": False}),
            "decline"
        )

    def test_operations_without_approval(self):
        with self.assertRaises(PermissionError):
            operations({"approved": False})

    @patch("agents.save_booking")
    def test_operations_with_approval(self, mock_save):
        result = operations({
            "approved": True,
            "booking": {
                "booking_id": "TEST001",
                "name": "Rahul",
                "item": "camera",
                "days": 3,
                "quantity": 2,
                "total": 4800
            }
        })
        mock_save.assert_called_once()
        self.assertIn("CONFIRMED", result["invoice"])

    def test_conversation_memory(self):
        result = remember({
            "history": [
                {"role": "user", "content": "Hello"},
                {"role": "assistant", "content": "Hi!"}
            ],
            "message": "I need a camera",
            "reply": "How many days?"
        })
        self.assertEqual(len(result["history"]), 4)

    def test_memory_limit(self):
        history = [
            {"role": "user", "content": str(i)}
            for i in range(50)
        ]
        result = remember({
            "history": history,
            "message": "Hello",
            "reply": "Hi"
        })
        self.assertEqual(len(result["history"]), 40)

    def test_graph_loaded(self):
        self.assertIsNotNone(team)


if __name__ == "__main__":
    unittest.main()
