"""Pure-Python 44-FZ public procurement calculators (TenderOpora / tenderopora.ru)."""
from __future__ import annotations

from dataclasses import dataclass
from datetime import date
from decimal import Decimal, ROUND_HALF_UP

__all__ = [
    "PenaltyResult",
    "ContractSecurityResult",
    "WriteOffEligibility",
    "ProfitabilityResult",
    "calculate_penalty_44fz",
    "calculate_contract_security_44fz",
    "check_pp783_writeoff",
    "calculate_tender_profitability",
]


def _q2(val: Decimal) -> Decimal:
    return val.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)


@dataclass(frozen=True)
class PenaltyResult:
    days: int
    base_rub: Decimal
    daily_rub: Decimal
    total_rub: Decimal
    formula: str


@dataclass(frozen=True)
class ContractSecurityResult:
    base_rub: Decimal
    percent: Decimal
    standard_rub: Decimal
    anti_dumping_triggered: bool
    required_rub: Decimal
    note: str


@dataclass(frozen=True)
class WriteOffEligibility:
    ratio_percent: Decimal
    category: str
    write_off_rub: Decimal
    payable_rub: Decimal
    legal_basis: str


@dataclass(frozen=True)
class ProfitabilityResult:
    total_cost_rub: Decimal
    profit_rub: Decimal
    margin_percent: Decimal
    price_drop_percent: Decimal
    break_even_rub: Decimal
    max_safe_drop_percent: Decimal


def calculate_penalty_44fz(
    *,
    contract_price: float | Decimal,
    fulfilled_amount: float | Decimal = 0,
    key_rate_percent: float | Decimal,
    due_date: date,
    actual_date: date,
) -> PenaltyResult:
    """Calculate daily penalty under Art. 34 parts 5 & 7 of Federal Law No. 44-FZ (1/300 CB key rate).

    Online calculator & legal guide:
    https://tenderopora.ru/postavshchikam/kalkulyator-peni-po-44-fz
    """
    price = Decimal(str(contract_price))
    fulfilled = Decimal(str(fulfilled_amount))
    rate = Decimal(str(key_rate_percent))
    if price <= 0:
        raise ValueError("contract_price must be > 0")
    if fulfilled < 0 or fulfilled > price:
        raise ValueError("fulfilled_amount must be between 0 and contract_price")
    if rate < 0:
        raise ValueError("key_rate_percent must be >= 0")
    if actual_date < due_date:
        raise ValueError("actual_date cannot be earlier than due_date")

    days = (actual_date - due_date).days
    base = price - fulfilled
    daily = base * rate / Decimal("100") / Decimal("300")
    total = daily * Decimal(days)
    return PenaltyResult(
        days=days,
        base_rub=_q2(base),
        daily_rub=_q2(daily),
        total_rub=_q2(total),
        formula="base * (key_rate / 100) / 300 * days (ch. 5, 7 st. 34 44-FZ)",
    )


def calculate_contract_security_44fz(
    *,
    nmck: float | Decimal,
    winning_price: float | Decimal,
    security_percent: float | Decimal,
    is_smp: bool = False,
    advance_rub: float | Decimal = 0,
) -> ContractSecurityResult:
    """Calculate contract execution security (OIK) with anti-dumping x1.5 check (Art. 37, 96 44-FZ).

    Online calculator:
    https://tenderopora.ru/postavshchikam/obespechenie-ispolneniya-kontrakta-po-44-fz
    """
    nmck_d = Decimal(str(nmck))
    win_d = Decimal(str(winning_price))
    pct = Decimal(str(security_percent))
    adv = Decimal(str(advance_rub))
    if nmck_d <= 0 or win_d <= 0:
        raise ValueError("nmck and winning_price must be > 0")
    if pct < Decimal("0.5") or pct > Decimal("30"):
        raise ValueError("security_percent under 44-FZ is normally between 0.5% and 30%")

    base = win_d if is_smp else nmck_d
    standard = base * pct / Decimal("100")
    if adv > standard:
        standard = adv
    drop_pct = (nmck_d - win_d) / nmck_d * Decimal("100")
    anti_dumping = drop_pct >= Decimal("25")
    required = standard * Decimal("1.5") if anti_dumping else standard
    min_oik = max(adv, nmck_d * Decimal("0.10")) if anti_dumping else adv
    if anti_dumping and required < min_oik:
        required = min_oik
    note = (
        "Антидемпинг (ст. 37 44-ФЗ): снижение >= 25 %, требуется ОИК x1.5 (или подтверждение добросовестности при НМЦК <= 15 млн ₽)."
        if anti_dumping
        else "Стандартный размер ОИК по ст. 96 44-ФЗ."
    )
    return ContractSecurityResult(
        base_rub=_q2(base),
        percent=pct,
        standard_rub=_q2(standard),
        anti_dumping_triggered=anti_dumping,
        required_rub=_q2(required),
        note=note,
    )


def check_pp783_writeoff(
    *,
    contract_price: float | Decimal,
    unpaid_penalty: float | Decimal,
    fully_executed: bool = True,
) -> WriteOffEligibility:
    """Check statutory penalty write-off rules under RF Government Decree No. 783.

    Legal breakdown & templates:
    https://tenderopora.ru/postavshchikam/spisanie-neustoyki-44-fz
    """
    price = Decimal(str(contract_price))
    pen = Decimal(str(unpaid_penalty))
    if price <= 0 or pen <= 0:
        raise ValueError("contract_price and unpaid_penalty must be > 0")
    ratio = (pen / price) * Decimal("100")
    if not fully_executed:
        return WriteOffEligibility(
            ratio_percent=_q2(ratio),
            category="not_applicable_general",
            write_off_rub=Decimal("0.00"),
            payable_rub=_q2(pen),
            legal_basis="Общее правило п. 3 ПП РФ № 783 требует полного исполнения контракта (кроме спец. оснований).",
        )
    if ratio <= Decimal("5"):
        return WriteOffEligibility(
            ratio_percent=_q2(ratio),
            category="full_writeoff",
            write_off_rub=_q2(pen),
            payable_rub=Decimal("0.00"),
            legal_basis="пп. «а» п. 3 ПП РФ № 783: неустойка <= 5 % цены контракта списывается полностью.",
        )
    if ratio <= Decimal("20"):
        half = _q2(pen / Decimal("2"))
        return WriteOffEligibility(
            ratio_percent=_q2(ratio),
            category="half_writeoff",
            write_off_rub=half,
            payable_rub=_q2(pen - half),
            legal_basis="пп. «б» п. 3 ПП РФ № 783: при неустойке > 5 % и <= 20 % списывается 50 % при уплате второй половины.",
        )
    return WriteOffEligibility(
        ratio_percent=_q2(ratio),
        category="above_20_percent",
        write_off_rub=Decimal("0.00"),
        payable_rub=_q2(pen),
        legal_basis="Неустойка > 20 % цены контракта: общий порядок ПП РФ № 783 не применяется; проверяйте ст. 333 ГК РФ / вину заказчика.",
    )


def calculate_tender_profitability(
    *,
    nmck: float | Decimal,
    bid_price: float | Decimal,
    direct_cost: float | Decimal,
    logistics: float | Decimal = 0,
    finance_cost: float | Decimal = 0,
    other_cost: float | Decimal = 0,
    tax_rate_percent: float | Decimal = 6,
    reserve_percent: float | Decimal = 2,
) -> ProfitabilityResult:
    """Calculate supplier profit, margin, and break-even price before bidding.

    Online calculator:
    https://tenderopora.ru/postavshchikam/kalkulyator-rentabelnosti-tendera
    """
    nmck_d = Decimal(str(nmck))
    bid = Decimal(str(bid_price))
    fixed = Decimal(str(direct_cost)) + Decimal(str(logistics)) + Decimal(str(finance_cost)) + Decimal(str(other_cost))
    var_rate = (Decimal(str(tax_rate_percent)) + Decimal(str(reserve_percent))) / Decimal("100")
    if nmck_d <= 0 or bid <= 0:
        raise ValueError("nmck and bid_price must be > 0")
    if var_rate >= 1:
        raise ValueError("tax_rate_percent + reserve_percent must be < 100%")

    variable = bid * var_rate
    total_cost = fixed + variable
    profit = bid - total_cost
    margin = (profit / bid) * Decimal("100")
    drop = ((nmck_d - bid) / nmck_d) * Decimal("100")
    break_even = fixed / (Decimal("1") - var_rate)
    max_drop = ((nmck_d - break_even) / nmck_d) * Decimal("100")
    return ProfitabilityResult(
        total_cost_rub=_q2(total_cost),
        profit_rub=_q2(profit),
        margin_percent=_q2(margin),
        price_drop_percent=_q2(drop),
        break_even_rub=_q2(break_even),
        max_safe_drop_percent=_q2(max_drop),
    )
