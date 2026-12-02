import unittest
from unittest.mock import patch

import tools


class TestDay9Integration(unittest.TestCase):

    def setUp(self):
        self.booking = {
            "booking_id": "TEST-DAY9-001",
            "name": "Test Customer",
            "item": "drone",
            "days": 3,
            "quantity": 2,
            "total": 9000,
            "approved": True
        }

    def test_01_email_function_exists(self):
        self.assertTrue(callable(tools.send_booking_email))

    def test_02_storage_function_exists(self):
        self.assertTrue(callable(tools.save_booking))

    def test_03_sheets_function_exists(self):
        self.assertTrue(callable(tools.get_booking_worksheet))

    def test_04_csv_fallback_exists(self):
        self.assertTrue(callable(tools.save_booking_csv))

    def test_05_unapproved_email_rejected(self):
        self.booking["approved"] = False

        with self.assertRaises(PermissionError):
            tools.send_booking_email(self.booking)

    def test_06_unapproved_booking_rejected(self):
        self.booking["approved"] = False

        with self.assertRaises(PermissionError):
            tools.save_booking(self.booking)

    @patch("tools.send_booking_email")
    @patch("tools.save_booking_storage")
    def test_07_approved_booking_sends_email(
        self, storage, email
    ):
        storage.return_value = "Booking saved successfully"
        email.return_value = True

        tools.save_booking(self.booking)

        storage.assert_called_once_with(self.booking)
        email.assert_called_once_with(self.booking)

    @patch("tools.send_booking_email")
    @patch("tools.save_booking_storage")
    def test_08_duplicate_booking_no_email(
        self, storage, email
    ):
        storage.return_value = "Booking already recorded"

        tools.save_booking(self.booking)

        email.assert_not_called()

    @patch("tools.send_booking_email")
    @patch("tools.save_booking_storage")
    def test_09_email_failure_preserves_booking(
        self, storage, email
    ):
        storage.return_value = "Booking saved successfully"
        email.return_value = False

        result = tools.save_booking(self.booking)

        self.assertEqual(
            result, "Booking saved successfully"
        )

    @patch("tools.save_booking_csv")
    @patch("tools.get_booking_worksheet")
    def test_10_sheets_failure_csv_fallback(
        self, worksheet, csv_storage
    ):
        worksheet.side_effect = ConnectionError("Test failure")
        csv_storage.return_value = "Saved to CSV"

        result = tools.save_booking_storage(self.booking)

        csv_storage.assert_called_once_with(self.booking)
        self.assertEqual(result, "Saved to CSV")

    @patch("tools.smtplib.SMTP")
    @patch.dict("tools.os.environ", {
        "GMAIL_ADDRESS": "sender@example.com",
        "GMAIL_APP_PASSWORD": "abcdefghijklmnop",
        "OWNER_EMAIL": "owner@example.com"
    })
    def test_11_gmail_delivery(self, smtp):
        server = smtp.return_value.__enter__.return_value

        result = tools.send_booking_email(self.booking)

        self.assertTrue(result)
        server.starttls.assert_called_once()
        server.login.assert_called_once()
        server.send_message.assert_called_once()


if __name__ == "__main__":
    unittest.main()
