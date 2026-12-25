import unittest
from datetime import date
from decimal import Decimal

from fz44_calc import (
    calculate_contract_security_44fz,
    calculate_penalty_44fz,
    calculate_tender_profitability,
    check_pp783_writeoff,
)


class TestFz44Calculators(unittest.TestCase):
    def test_supplier_penalty_example(self):
        res = calculate_penalty_44fz(
            contract_price=1_000_000,
            fulfilled_amount=400_000,
            key_rate_percent=16,
            due_date=date(2026, 9, 10),
            actual_date=date(2026, 9, 20),
        )
        self.assertEqual(res.days, 10)
        self.assertEqual(res.base_rub, Decimal("600000.00"))
        self.assertEqual(res.daily_rub, Decimal("320.00"))
        self.assertEqual(res.total_rub, Decimal("3200.00"))

    def test_customer_payment_delay_penalty(self):
        res = calculate_penalty_44fz(
            contract_price=500_000,
            fulfilled_amount=0,
            key_rate_percent=16,
            due_date=date(2026, 9, 1),
            actual_date=date(2026, 9, 16),
        )
        self.assertEqual(res.days, 15)
        self.assertEqual(res.total_rub, Decimal("4000.00"))

    def test_pp783_writeoff_tiers(self):
        full = check_pp783_writeoff(contract_price=1_000_000, unpaid_penalty=45_000)
        self.assertEqual(full.category, "full_writeoff")
        self.assertEqual(full.payable_rub, Decimal("0.00"))

        half = check_pp783_writeoff(contract_price=1_000_000, unpaid_penalty=120_000)
        self.assertEqual(half.category, "half_writeoff")
        self.assertEqual(half.write_off_rub, Decimal("60000.00"))
        self.assertEqual(half.payable_rub, Decimal("60000.00"))

        over = check_pp783_writeoff(contract_price=1_000_000, unpaid_penalty=250_000)
        self.assertEqual(over.category, "above_20_percent")
        self.assertEqual(over.write_off_rub, Decimal("0.00"))

    def test_oik_antidumping(self):
        res = calculate_contract_security_44fz(
            nmck=5_000_000,
            winning_price=3_500_000,
            security_percent=10,
            is_smp=True,
        )
        self.assertTrue(res.anti_dumping_triggered)
        self.assertEqual(res.base_rub, Decimal("3500000.00"))
        self.assertEqual(res.standard_rub, Decimal("350000.00"))
        self.assertEqual(res.required_rub, Decimal("525000.00"))

    def test_profitability_breakeven(self):
        res = calculate_tender_profitability(
            nmck=1_000_000,
            bid_price=900_000,
            direct_cost=650_000,
            logistics=50_000,
            tax_rate_percent=6,
            reserve_percent=2,
        )
        self.assertEqual(res.price_drop_percent, Decimal("10.00"))
        self.assertEqual(res.profit_rub, Decimal("128000.00"))
        self.assertTrue(res.break_even_rub < Decimal("900000.00"))


if __name__ == "__main__":
    unittest.main()
