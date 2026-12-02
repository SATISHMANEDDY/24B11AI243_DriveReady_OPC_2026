
import unittest

from unittest.mock import patch

from pydantic import ValidationError
from langchain_core.messages import HumanMessage
from langgraph.types import Command

from uuid import uuid4

from tools import (
    show_catalog,
    calculate_total,
    prepare_rental,
    save_rental
)

from graph import (
    graph,
    RentalRequest,
    after_sales,
    after_approval
)


class TestTechGearRentals(unittest.TestCase):

    # Test 1: Product catalogue
    def test_catalog(self):

        self.assertIn("Ps5", show_catalog())
        self.assertIn("Camera", show_catalog())


    # Test 2: PS5 rental calculation
    def test_ps5_price(self):

        self.assertEqual(
            calculate_total("ps5", 3, 1),
            2400
        )


    # Test 3: iPhone rental calculation
    def test_iphone_price(self):

        self.assertEqual(
            calculate_total("iphone", 2, 1),
            2000
        )


    # Test 4: Multiple products
    def test_quantity(self):

        self.assertEqual(
            calculate_total("camera", 2, 3),
            7200
        )


    # Test 5: Invalid product
    def test_invalid_product(self):

        with self.assertRaises(ValueError):

            prepare_rental("Ravi", "car", 2, 1)


    # Test 6: Invalid rental duration
    def test_invalid_days(self):

        with self.assertRaises(ValidationError):

            prepare_rental("Ravi", "ps5", 0, 1)


    # Test 7: Maximum rental duration
    def test_maximum_days(self):

        with self.assertRaises(ValidationError):

            prepare_rental("Ravi", "ps5", 31, 1)


    # Test 8: Invalid quantity
    def test_invalid_quantity(self):

        with self.assertRaises(ValidationError):

            prepare_rental("Ravi", "ps5", 3, 0)


    # Test 9: Null quantity parsing
    def test_null_quantity(self):

        request = RentalRequest(
            intent="general",
            quantity=None
        )

        self.assertIsNone(request.quantity)


    # Test 10: Rental draft preparation
    def test_rental_draft(self):

        draft = prepare_rental(
            "Ravi", "ps5", 3, 1
        )

        self.assertEqual(draft["name"], "Ravi")
        self.assertEqual(draft["total"], 2400)


    # Test 11: General conversation routing
    def test_general_routing(self):

        self.assertEqual(
            after_sales({"rental": None}),
            "end"
        )


    # Test 12: Rental approval routing
    def test_rental_routing(self):

        draft = prepare_rental(
            "Ravi", "ps5", 3, 1
        )

        self.assertEqual(
            after_sales({"rental": draft}),
            "owner_approval"
        )


    # Test 13: Approved routing
    def test_approved_routing(self):

        self.assertEqual(
            after_approval({"approved": True}),
            "operations"
        )


    # Test 14: Rejected routing
    def test_rejected_routing(self):

        self.assertEqual(
            after_approval({"approved": False}),
            "decline"
        )


    # Test 15: Unauthorized storage prevention
    def test_unauthorized_save(self):

        draft = prepare_rental(
            "Ravi", "ps5", 3, 1
        )

        with self.assertRaises(PermissionError):

            save_rental(
                draft,
                approved=False
            )


    # Test 16: Complete approval workflow
    @patch("graph.save_rental")
    @patch("graph.understand_request")
    def test_approval_workflow(
        self, mock_intent, mock_save
    ):

        mock_intent.return_value = RentalRequest(
            intent="rental",
            name="Ravi",
            item="ps5",
            days=3,
            quantity=1
        )

        config = {
            "configurable": {
                "thread_id": str(uuid4())
            }
        }

        result = graph.invoke(
            {
                "messages": [
                    HumanMessage(
                        content="Rent a PS5 for 3 days"
                    )
                ]
            },
            config=config
        )

        self.assertTrue(
            result.get("__interrupt__")
        )

        mock_save.assert_not_called()

        result = graph.invoke(
            Command(resume="yes"),
            config=config
        )

        mock_save.assert_called_once()

        self.assertIn(
            "approved",
            result["reply"].lower()
        )


    # Test 17: Complete rejection workflow
    @patch("graph.save_rental")
    @patch("graph.understand_request")
    def test_rejection_workflow(
        self, mock_intent, mock_save
    ):

        mock_intent.return_value = RentalRequest(
            intent="rental",
            name="Rahul",
            item="camera",
            days=2,
            quantity=1
        )

        config = {
            "configurable": {
                "thread_id": str(uuid4())
            }
        }

        result = graph.invoke(
            {
                "messages": [
                    HumanMessage(
                        content="Rent a camera for 2 days"
                    )
                ]
            },
            config=config
        )

        self.assertTrue(
            result.get("__interrupt__")
        )

        result = graph.invoke(
            Command(resume="no"),
            config=config
        )

        mock_save.assert_not_called()

        self.assertIn(
            "declined",
            result["reply"].lower()
        )


if __name__ == "__main__":

    unittest.main(verbosity=2)
