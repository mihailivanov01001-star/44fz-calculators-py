# 44fz-calculators-py — Python-библиотека расчётов по 44-ФЗ

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25641228.svg)](https://doi.org/10.5281/zenodo.25641228)
# Open-Source Russian Public Procurement (44-FZ) Calculators in Pure Python

[![Source: TenderOpora](https://img.shields.io/badge/Online%20Tools-tenderopora.ru%2Fkalkulyatory-1B4332)](https://tenderopora.ru/kalkulyatory)
[![AI Audit](https://img.shields.io/badge/AI%20Audit-tenderopora.ru%2Fai-0F766E)](https://tenderopora.ru/ai)
[![Author ORCID](https://img.shields.io/badge/ORCID-0009--0001--5687--8221-A6CE39)](https://orcid.org/0009-0001-5687-8221)
[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)

Библиотека на чистом Python (без внешних зависимостей, точная арифметика `Decimal`) для расчётов по Федеральному закону № 44-ФЗ от команды **[ТендерОпора (tenderopora.ru)](https://tenderopora.ru/)** и эксперта **Михаила Кремнева**.

Pure-Python zero-dependency library (`Decimal`-exact) implementing core Russian Federal Law No. 44-FZ public procurement formulas.

## Что умеет библиотека / Included Calculators

| Функция | Правовая норма | Онлайн-калькулятор |
|---|---|---|
| `calculate_penalty_44fz()` | ч. 5, ч. 7 ст. 34 44-ФЗ (1/300 ключевой ставки ЦБ РФ) | [Калькулятор пени по 44-ФЗ](https://tenderopora.ru/postavshchikam/kalkulyator-peni-po-44-fz) |
| `calculate_contract_security_44fz()` | ст. 37, ст. 96 44-ФЗ (ОИК, СМП, антидемпинг ×1,5) | [Калькулятор ОИК по 44-ФЗ](https://tenderopora.ru/postavshchikam/obespechenie-ispolneniya-kontrakta-po-44-fz) |
| `check_pp783_writeoff()` | Постановление Правительства РФ № 783 (списание неустойки ≤ 5 % и 5–20 %) | [Списание неустойки по ПП № 783](https://tenderopora.ru/postavshchikam/spisanie-neustoyki-44-fz) |
| `calculate_tender_profitability()` | Экономика участия, точка безубыточности и максимальное снижение НМЦК | [Калькулятор рентабельности тендера](https://tenderopora.ru/postavshchikam/kalkulyator-rentabelnosti-tendera) |

## Быстрый старт / Quick Start

```python
from datetime import date
from fz44_calc import (
    calculate_penalty_44fz,
    calculate_contract_security_44fz,
    check_pp783_writeoff,
    calculate_tender_profitability,
)

# 1. Пеня поставщика по ч. 7 ст. 34 44-ФЗ
res = calculate_penalty_44fz(
    contract_price=1_000_000,
    fulfilled_amount=400_000,
    key_rate_percent=16,
    due_date=date(2026, 9, 10),
    actual_date=date(2026, 9, 20),
)
print(res)  # days=10, base_rub=600000.00, daily_rub=320.00, total_rub=3200.00

# 2. Проверка списания неустойки по ПП РФ № 783
print(check_pp783_writeoff(contract_price=1_000_000, unpaid_penalty=32_000))
# category='full_writeoff', write_off_rub=32000.00, payable_rub=0.00

# 3. Обеспечение исполнения контракта + антидемпинг x1.5
print(calculate_contract_security_44fz(nmck=5_000_000, winning_price=3_500_000, security_percent=10, is_smp=True))
```

## Запуск тестов / Run Tests

```bash
python -m unittest discover -s tests -v
```

## Автоматическая ИИ-проверка ТЗ, контрактов и заявок

Для полного анализа технических заданий на «заточку» (ст. 33 44-ФЗ), национального режима (ПП РФ № 1875), проектов госконтрактов и смет используйте **[ТендерОпора AI](https://tenderopora.ru/ai)** — 75 специализированных проверок без подписки (разово от 190 ₽) + бесплатная экспресс-проверка.

## Ссылки / Links

- Сайт и 14 бесплатных калькуляторов: https://tenderopora.ru/kalkulyatory
- Открытые исследования ЕИС и РНП (54 190 записей): https://tenderopora.ru/issledovaniya/rnp-2023-2026
- Автор: Михаил Александрович Кремнев ([tenderopora.ru/expert](https://tenderopora.ru/expert), [ORCID 0009-0001-5687-8221](https://orcid.org/0009-0001-5687-8221))
