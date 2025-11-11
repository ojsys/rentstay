import requests
from django.conf import settings
from decimal import Decimal


class PaystackAPI:
    """Paystack payment integration"""

    BASE_URL = "https://api.paystack.co"

    def __init__(self):
        self.secret_key = settings.PAYSTACK_SECRET_KEY
        self.public_key = settings.PAYSTACK_PUBLIC_KEY
        self.headers = {
            "Authorization": f"Bearer {self.secret_key}",
            "Content-Type": "application/json",
        }

    def initialize_transaction(self, email, amount, reference, metadata=None):
        """
        Initialize a payment transaction

        Args:
            email: Customer email
            amount: Amount in kobo (multiply naira by 100)
            reference: Unique transaction reference
            metadata: Optional metadata dictionary

        Returns:
            dict: Response from Paystack API
        """
        url = f"{self.BASE_URL}/transaction/initialize"

        # Convert amount to kobo (Paystack uses kobo)
        amount_in_kobo = int(Decimal(str(amount)) * 100)

        payload = {
            "email": email,
            "amount": amount_in_kobo,
            "reference": reference,
            "callback_url": f"{settings.FRONTEND_URL}/payment/callback",
        }

        if metadata:
            payload["metadata"] = metadata

        try:
            response = requests.post(url, json=payload, headers=self.headers)
            response.raise_for_status()
            return {
                "success": True,
                "data": response.json()
            }
        except requests.exceptions.RequestException as e:
            return {
                "success": False,
                "error": str(e)
            }

    def verify_transaction(self, reference):
        """
        Verify a transaction

        Args:
            reference: Transaction reference

        Returns:
            dict: Verification response
        """
        url = f"{self.BASE_URL}/transaction/verify/{reference}"

        try:
            response = requests.get(url, headers=self.headers)
            response.raise_for_status()
            data = response.json()

            if data.get("status") and data.get("data", {}).get("status") == "success":
                return {
                    "success": True,
                    "data": data["data"]
                }
            else:
                return {
                    "success": False,
                    "error": "Transaction verification failed"
                }
        except requests.exceptions.RequestException as e:
            return {
                "success": False,
                "error": str(e)
            }

    def create_transfer_recipient(self, account_number, bank_code, name):
        """
        Create a transfer recipient (for caution fee refunds)

        Args:
            account_number: Bank account number
            bank_code: Bank code
            name: Account name

        Returns:
            dict: Recipient data
        """
        url = f"{self.BASE_URL}/transferrecipient"

        payload = {
            "type": "nuban",
            "name": name,
            "account_number": account_number,
            "bank_code": bank_code,
            "currency": "NGN"
        }

        try:
            response = requests.post(url, json=payload, headers=self.headers)
            response.raise_for_status()
            return {
                "success": True,
                "data": response.json()
            }
        except requests.exceptions.RequestException as e:
            return {
                "success": False,
                "error": str(e)
            }

    def initiate_transfer(self, recipient_code, amount, reason):
        """
        Initiate a transfer (for caution fee refunds)

        Args:
            recipient_code: Recipient code from create_transfer_recipient
            amount: Amount in kobo
            reason: Transfer reason

        Returns:
            dict: Transfer response
        """
        url = f"{self.BASE_URL}/transfer"

        # Convert amount to kobo
        amount_in_kobo = int(Decimal(str(amount)) * 100)

        payload = {
            "source": "balance",
            "amount": amount_in_kobo,
            "recipient": recipient_code,
            "reason": reason
        }

        try:
            response = requests.post(url, json=payload, headers=self.headers)
            response.raise_for_status()
            return {
                "success": True,
                "data": response.json()
            }
        except requests.exceptions.RequestException as e:
            return {
                "success": False,
                "error": str(e)
            }

    def get_banks(self):
        """
        Get list of Nigerian banks

        Returns:
            dict: List of banks
        """
        url = f"{self.BASE_URL}/bank"

        try:
            response = requests.get(url, headers=self.headers)
            response.raise_for_status()
            return {
                "success": True,
                "data": response.json()
            }
        except requests.exceptions.RequestException as e:
            return {
                "success": False,
                "error": str(e)
            }

    def verify_account(self, account_number, bank_code):
        """
        Verify bank account

        Args:
            account_number: Bank account number
            bank_code: Bank code

        Returns:
            dict: Account verification response
        """
        url = f"{self.BASE_URL}/bank/resolve"
        params = {
            "account_number": account_number,
            "bank_code": bank_code
        }

        try:
            response = requests.get(url, headers=self.headers, params=params)
            response.raise_for_status()
            return {
                "success": True,
                "data": response.json()
            }
        except requests.exceptions.RequestException as e:
            return {
                "success": False,
                "error": str(e)
            }


# Singleton instance
paystack = PaystackAPI()
