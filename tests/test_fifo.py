from collections import defaultdict
from datetime import datetime, timedelta, timezone
from decimal import Decimal as D

import pytest

from myfuturetrade.fifo import allocate
from myfuturetrade.ledger import Ledger, exact

T0 = datetime(2026, 1, 1, 12, 0, tzinfo=timezone.utc)
RATE = {"eur_rate": D("0.86"), "eur_source": "Testkurs", "eur_time": T0}


@pytest.fixture
def book(tmp_path):
    ledger = Ledger(tmp_path / "book.sqlite3")
    ledger.start(time=T0, quantity=D("1000"), **RATE)
    return ledger


def add(ledger, method, coin, quantity, price, fee="0", fee_currency="USDT", minutes=0):
    return getattr(ledger, method)(
        time=T0 + timedelta(minutes=minutes), pair=f"{coin}USDT", quantity=D(quantity),
        price=D(price), fee=D(fee), fee_currency=fee_currency, **RATE)


def parts(ledger, currency):
    """Allocations of one currency as (outflow, inflow, quantity), after checking the sums."""
    bookings = ledger.bookings()
    allocations = allocate(bookings)
    allocated, inflows = defaultdict(D), defaultdict(D)
    with exact():
        for a in allocations:
            assert a.quantity > 0
            allocated[a.currency, a.outflow_id] += a.quantity
        for b in bookings:
            inflows[b.inflow[0]] += b.inflow[1]
    # Every outflow is allocated completely, and nothing else is.
    assert allocated == {(b.outflow[0], b.id): b.outflow[1] for b in bookings if b.outflow}
    # Inflows minus allocated outflows equal the balance, USDT included.
    with exact():
        for (name, _), quantity in allocated.items():
            inflows[name] -= quantity
    assert inflows == ledger.balances()
    return [(a.outflow_id, a.inflow_id, a.quantity) for a in allocations
            if a.currency == currency]


def test_start_only(book):
    assert allocate(book.bookings()) == []


def test_partial_sales_of_one_buy(book):
    add(book, "buy", "BTC", "2", "100")
    add(book, "sell", "BTC", "0.5", "100")
    add(book, "sell", "BTC", "1.5", "100")
    assert parts(book, "BTC") == [(3, 2, D("0.5")), (4, 2, D("1.5"))]


def test_sale_across_several_buys(book):
    for quantity in ("1", "2", "3"):
        add(book, "buy", "BTC", quantity, "100")
    add(book, "sell", "BTC", "4", "100")
    assert parts(book, "BTC") == [(5, 2, D("1")), (5, 3, D("2")), (5, 4, D("1"))]


def test_coins_are_kept_apart(book):
    add(book, "buy", "BTC", "1", "100")
    add(book, "buy", "ETH", "5", "10")
    add(book, "buy", "BTC", "1", "100")
    add(book, "sell", "ETH", "5", "10")
    add(book, "sell", "BTC", "2", "100")
    assert parts(book, "ETH") == [(5, 3, D("5"))]
    assert parts(book, "BTC") == [(6, 2, D("1")), (6, 4, D("1"))]


def test_equal_times_use_booking_number(book):
    for _ in range(3):
        add(book, "buy", "BTC", "1", "100", minutes=5)
    add(book, "sell", "BTC", "2", "100", minutes=5)
    assert len({b.time for b in book.bookings()[1:]}) == 1
    expected = [(5, 2, D("1")), (5, 3, D("1"))]
    assert parts(book, "BTC") == expected
    # The order of the input does not matter, only the number.
    reverse = allocate(reversed(book.bookings()))
    assert [(a.outflow_id, a.inflow_id, a.quantity) for a in reverse
            if a.currency == "BTC"] == expected


def test_buy_with_fee_in_usdt(book):
    add(book, "buy", "BTC", "1", "100", fee="1")
    add(book, "sell", "BTC", "1", "100")
    assert parts(book, "BTC") == [(3, 2, D("1"))]
    assert parts(book, "USDT") == [(2, 1, D("101"))]


def test_buy_with_fee_in_coin(book):
    add(book, "buy", "BTC", "1", "100", fee="0.001", fee_currency="BTC")
    add(book, "sell", "BTC", "0.999", "100")
    assert parts(book, "BTC") == [(3, 2, D("0.999"))]
    assert parts(book, "USDT") == [(2, 1, D("100"))]
    assert book.balances()["BTC"] == 0


def test_sale_with_fee_creates_net_usdt_lot(book):
    add(book, "buy", "BTC", "10", "100")  # uses up the start balance
    add(book, "sell", "BTC", "1", "100", fee="2")
    add(book, "buy", "ETH", "1", "98")
    assert parts(book, "USDT") == [(2, 1, D("1000")), (4, 3, D("98"))]


def test_many_decimal_places_stay_exact(book):
    tiny = "0.000000000000000000000000000000000001"
    add(book, "buy", "BTC", "1", "100")
    add(book, "buy", "BTC", tiny, "100")
    add(book, "sell", "BTC", "1." + "0" * 35 + "1", "100")
    assert parts(book, "BTC") == [(4, 2, D("1")), (4, 3, D(tiny))]


def test_split_is_exact_beyond_default_precision(book):
    """The default context (28 digits) would round the parts, the sums would still fit."""
    quantity = "1.0000000000000000000000000000000000001"
    add(book, "buy", "BTC", quantity, "100")
    add(book, "buy", "BTC", quantity, "100")
    add(book, "sell", "BTC", "0.3", "100")
    add(book, "sell", "BTC", "1.7", "100")
    assert parts(book, "BTC") == [
        (4, 2, D("0.3")),
        (5, 2, D("0.7000000000000000000000000000000000001")),
        (5, 3, D("0.9999999999999999999999999999999999999")),
    ]


def test_outflow_without_inflow_is_an_error(book):
    add(book, "buy", "BTC", "1", "100")
    with pytest.raises(ValueError, match="Abgang ohne Zugang"):
        allocate(book.bookings()[1:])


def test_worked_example(book):
    """Hand-calculated: 1000 USDT start, two buys, a partial sale, one more buy."""
    add(book, "buy", "BTC", "2", "200", fee="0.4", minutes=1)
    # USDT 1000 - 400.4 = 599.6, BTC 2
    add(book, "buy", "BTC", "1", "300", fee="0.001", fee_currency="BTC", minutes=2)
    # USDT 599.6 - 300 = 299.6, BTC 2 + 0.999 = 2.999
    add(book, "sell", "BTC", "2.5", "400", fee="1", minutes=3)
    # USDT 299.6 + 999 = 1298.6, BTC 0.499
    add(book, "buy", "ETH", "10", "50", fee="0.5", minutes=4)
    # USDT 1298.6 - 500.5 = 798.1, ETH 10

    assert book.balances() == {"USDT": D("798.1"), "BTC": D("0.499"), "ETH": D("10")}
    assert parts(book, "BTC") == [(4, 2, D("2")), (4, 3, D("0.5"))]
    assert parts(book, "USDT") == [
        (2, 1, D("400.4")),
        (3, 1, D("300")),
        (5, 1, D("299.6")),  # rest of the start balance
        (5, 4, D("200.9")),  # remainder from the sale
    ]
