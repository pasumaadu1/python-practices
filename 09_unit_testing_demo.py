import asyncio
import unittest
from unittest.mock import patch

# ==========================================================
# Unit Testing (unittest + Mock + Async Testing)
# Real-world பயன்பாடு: External API / DB-ஐத் தொடாமல்
# கோட் சரியாக வேலை செய்கிறதா என்பதை CI/CD-ல் தானாகச் சரிபார்த்தல்
# ==========================================================


# --- சோதனை செய்யப்பட வேண்டிய Application Code ---
def calculate_discount(price: float, percent: float) -> float:
    if price < 0 or not (0 <= percent <= 100):
        raise ValueError("விலை மற்றும் தள்ளுபடி சதவீதம் சரியான வரம்பில் இருக்க வேண்டும்")
    return round(price * (1 - percent / 100), 2)


def fetch_exchange_rate(currency: str) -> float:
    """நிஜத்தில் External API-ஐ அழைக்கும் function (Test-ல் Mock செய்வோம்)."""
    raise RuntimeError("Real API should not be called inside unit tests!")


def convert_to_inr(amount: float, currency: str) -> float:
    rate = fetch_exchange_rate(currency)
    return round(amount * rate, 2)


async def fetch_user_status(user_id: int) -> dict:
    await asyncio.sleep(0.05)
    return {"user_id": user_id, "active": True}


# --- Unit Tests ---
class TestBillingLogic(unittest.TestCase):
    def test_valid_discount(self):
        self.assertEqual(calculate_discount(1000, 15), 850.0)
        self.assertEqual(calculate_discount(500, 0), 500.0)

    def test_invalid_discount_raises_error(self):
        with self.assertRaises(ValueError):
            calculate_discount(-100, 10)
        with self.assertRaises(ValueError):
            calculate_discount(100, 150)

    @patch(f"{__name__}.fetch_exchange_rate", return_value=84.5)
    def test_currency_conversion_with_mock(self, mock_rate):
        """External API-ஐ நிஜமாக அழைக்காமல் Mock மதிப்பைக் கொடுத்து சோதனை செய்தல்."""
        result = convert_to_inr(10, "USD")
        self.assertEqual(result, 845.0)
        mock_rate.assert_called_once_with("USD")


class TestAsyncService(unittest.IsolatedAsyncioTestCase):
    async def test_fetch_user_status(self):
        """Async function-ஐ unittest மூலம் சோதனை செய்தல்."""
        res = await fetch_user_status(7)
        self.assertTrue(res["active"])
        self.assertEqual(res["user_id"], 7)


if __name__ == "__main__":
    unittest.main(verbosity=2)
