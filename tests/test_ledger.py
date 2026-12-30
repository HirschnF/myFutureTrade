import sqlite3
import threading
from contextlib import closing
from datetime import datetime, timedelta, timezone
from decimal import Decimal as D

import pytest

from myfuturetrade.ledger import DEFAULT_PATH, Ledger, LedgerError

T0 = datetime(2026, 1, 1, 12, 0, tzinfo=timezone.utc)
RATE = {"eur_rate": D("0.86"), "eur_source": "Testkurs", "eur_time": T0}


def trade(**changes):
    values = {"time": T0, "pair": "BTCUSDT", "quantity": D("1"), "price": D("100"),
              "fee": D("1"), "fee_currency": "USDT", **RATE}
    return {**values, **changes}


@pytest.fixture
def empty(tmp_path):
    return Ledger(tmp_path / "sub" / "book.sqlite3")


@pytest.fixture
def book(empty):
    """1000 USDT start, then 2 BTC bought for 200 USDT + 1 USDT fee."""
    empty.start(time=T0, quantity=D("1000"), **RATE)
    empty.buy(**trade(quantity=D("2")))
    return empty


def test_default_path_is_in_ignored_data_folder():
    assert DEFAULT_PATH.parts[-2:] == ("data", "handelsbuch.sqlite3")


def test_values_survive_storage_exactly(empty):
    empty.start(time=T0, quantity=D("1000.00"), **RATE)
    values = trade(
        time=T0 + timedelta(microseconds=123457),
        quantity=D("0.123456789012345678901234567890123456789"),
        price=D("98765.432109876543210987654321098765432100"),
        fee=D("1E-30"),
        eur_rate=D("0.8600000000000000000000000000000000000000001"),
        eur_time=T0 - timedelta(microseconds=1),
    )
    with pytest.raises(LedgerError):  # costs about 12193 USDT
        empty.buy(**values)
    values["price"] = D("5.432109876543210987654321098765432100")
    returned = empty.buy(**values)

    start, stored = Ledger(empty.path).bookings()
    assert stored == returned
    assert (stored.id, stored.kind) == (2, "buy")
    for name, value in values.items():
        assert str(getattr(stored, name)) == str(value)
    assert str(start.quantity) == "1000.00"
    assert (start.id, start.kind, start.pair, start.price, start.fee, start.fee_currency) == (
        1, "start", None, None, None, None)


def test_calculation_is_exact_beyond_default_precision(empty):
    empty.start(time=T0, quantity=D("1000"), **RATE)
    empty.buy(**trade(quantity=D("1.00000000000000000001"), price=D("1.00000000000000000001"),
                      fee=D("0")))
    assert empty.balances()["USDT"] == D("998.9999999999999999999799999999999999999999")


def test_balance_that_cannot_be_exact_is_rejected(empty):
    """1E+990 - 1E-20 needs more than 1000 digits, so no balance could be read."""
    empty.start(time=T0, quantity=D("1E+990"), **RATE)
    before = empty.bookings()
    with pytest.raises(LedgerError, match="exakte Rechnung"):
        empty.buy(**trade(quantity=D("1E-20"), price=D("1"), fee=D("0")))
    assert empty.bookings() == before
    assert empty.balances() == {"USDT": D("1E+990")}


def test_times_are_stored_in_utc(empty):
    local = T0.astimezone(timezone(timedelta(hours=2)))
    empty.start(time=local, quantity=D("1"), **{**RATE, "eur_time": local})
    booking = empty.bookings()[0]
    assert booking.time == booking.eur_time == T0
    assert booking.time.utcoffset() == booking.eur_time.utcoffset() == timedelta(0)


@pytest.mark.parametrize("method, values, currency, inflow, outflow", [
    ("buy", {}, "BTC", ("BTC", D("1")), ("USDT", D("101"))),
    ("buy", {"fee": D("0.1"), "fee_currency": "BTC"}, "BTC", ("BTC", D("0.9")),
     ("USDT", D("100"))),
    ("sell", {}, "BTC", ("USDT", D("99")), ("BTC", D("1"))),
])
def test_flows(book, method, values, currency, inflow, outflow):
    before = book.balances()
    booking = getattr(book, method)(**trade(**values))
    assert (booking.inflow, booking.outflow) == (inflow, outflow)
    after = book.balances()
    assert after[inflow[0]] == before[inflow[0]] + inflow[1]
    assert after[outflow[0]] == before[outflow[0]] - outflow[1]


def test_start_flow(empty):
    booking = empty.start(time=T0, quantity=D("1000"), **RATE)
    assert (booking.inflow, booking.outflow) == (("USDT", D("1000")), None)
    assert empty.balances() == {"USDT": D("1000")}


def test_whole_balance_can_be_spent_and_sold(empty):
    empty.start(time=T0, quantity=D("101"), **RATE)
    empty.buy(**trade())
    empty.sell(**trade(fee=D("0")))
    assert empty.balances() == {"USDT": D("100"), "BTC": D("0")}


LATER = T0 + timedelta(seconds=1)
BOTH = [
    ("zero quantity", {"quantity": D("0")}, "Menge"),
    ("negative quantity", {"quantity": D("-1")}, "Menge"),
    ("float quantity", {"quantity": 1.0}, "Menge.*float"),
    ("nan quantity", {"quantity": D("NaN")}, "Menge"),
    ("infinite quantity", {"quantity": D("Infinity")}, "Menge"),
    ("zero price", {"price": D("0")}, "Preis"),
    ("negative price", {"price": D("-1")}, "Preis"),
    ("float price", {"price": 100.0}, "Preis.*float"),
    ("negative fee", {"fee": D("-0.1")}, "Gebühr"),
    ("float fee", {"fee": 1.0}, "Gebühr.*float"),
    ("third fee coin", {"fee_currency": "MX"}, "Gebühr nur in"),
    ("third fee coin, zero fee", {"fee": D("0"), "fee_currency": "MX"}, "Gebühr nur in"),
    ("no fee currency", {"fee_currency": None}, "Gebühr nur in"),
    ("zero rate", {"eur_rate": D("0")}, "Euro-Kurs"),
    ("negative rate", {"eur_rate": D("-1")}, "Euro-Kurs"),
    ("float rate", {"eur_rate": 0.86}, "Euro-Kurs.*float"),
    ("no rate", {"eur_rate": None}, "Euro-Kurs"),
    ("no source", {"eur_source": None}, "Quelle"),
    ("blank source", {"eur_source": " "}, "Quelle"),
    ("no rate time", {"eur_time": None}, "Kurszeit fehlt"),
    ("naive rate time", {"eur_time": T0.replace(tzinfo=None)}, "Kurszeit.*Zeitzone"),
    ("rate time after trade", {"eur_time": LATER}, "Kurszeit liegt nach"),
    ("no time", {"time": None}, "Zeitpunkt fehlt"),
    ("naive time", {"time": T0.replace(tzinfo=None)}, "Zeitpunkt.*Zeitzone"),
    ("before last booking", {"time": T0 - timedelta(microseconds=1),
                             "eur_time": T0 - timedelta(days=1)}, "vor der letzten"),
    ("pair without USDT", {"pair": "BTCEUR"}, "Handelspaar"),
    ("USDT against itself", {"pair": "USDTUSDT"}, "Handelspaar"),
    ("lower case pair", {"pair": "btcUSDT"}, "Handelspaar"),
    ("no pair", {"pair": None}, "Handelspaar"),
    ("too many digits", {"quantity": D("1E-2000")}, "zu viele Stellen"),
]
REJECTED = [(method, *case) for method in ("buy", "sell") for case in BOTH] + [
    ("buy", "over balance", {"quantity": D("8"), "fee": D("0")}, "Bestand reicht nicht"),
    ("buy", "over balance by fee", {"quantity": D("7.99"), "fee": D("0.01")},
     "Bestand reicht nicht"),
    ("buy", "fee eats inflow", {"fee": D("1"), "fee_currency": "BTC"}, "ganzen Zugang"),
    ("buy", "fee over inflow", {"fee": D("2"), "fee_currency": "BTC"}, "ganzen Zugang"),
    ("sell", "over balance", {"quantity": D("2.000000000000000000000000000001")},
     "Bestand reicht nicht"),
    ("sell", "coin not held", {"pair": "ETHUSDT"}, "Bestand reicht nicht"),
    ("sell", "fee eats inflow", {"fee": D("100")}, "ganzen Zugang"),
    ("sell", "fee in sold coin", {"fee": D("0.1"), "fee_currency": "BTC"}, "Gebühr nur in"),
]


@pytest.mark.parametrize("method, name, changes, message", REJECTED,
                         ids=[f"{case[0]}: {case[1]}" for case in REJECTED])
def test_rejected_trade_leaves_ledger_unchanged(book, method, name, changes, message):
    # balance: 799 USDT and 2 BTC
    before = book.bookings()
    values = trade(**changes)
    with pytest.raises(LedgerError, match=message):
        getattr(book, method)(**values)
    assert book.bookings() == before


@pytest.mark.parametrize("changes", [
    {"quantity": D("0")}, {"quantity": D("-1")}, {"quantity": 1000.0},
    {"time": T0.replace(tzinfo=None)}, {"eur_rate": None}, {"eur_rate": D("0")},
    {"eur_rate": 0.86}, {"eur_source": ""}, {"eur_time": None}, {"eur_time": LATER},
])
def test_rejected_start_leaves_ledger_empty(empty, changes):
    with pytest.raises(LedgerError):
        empty.start(**{"time": T0, "quantity": D("1000"), **RATE, **changes})
    assert empty.bookings() == []


def test_start_must_be_first_and_only_once(empty):
    with pytest.raises(LedgerError, match="erste Buchung"):
        empty.buy(**trade())
    assert empty.bookings() == []
    empty.start(time=T0, quantity=D("1000"), **RATE)
    with pytest.raises(LedgerError, match="erste Buchung"):
        empty.start(time=T0, quantity=D("1000"), **RATE)
    assert len(empty.bookings()) == 1


COPY = "SELECT {id}, kind, time, pair, '999', price, fee, fee_currency, eur_rate, " \
       "eur_source, eur_time FROM bookings WHERE id = 2"


@pytest.mark.parametrize("sql", [
    "UPDATE bookings SET quantity = '999'",
    "UPDATE bookings SET eur_source = 'x' WHERE id = 1",
    "UPDATE OR REPLACE bookings SET id = 1 WHERE id = 2",
    "DELETE FROM bookings",
    "DELETE FROM bookings WHERE id = 2",
    "INSERT OR REPLACE INTO bookings " + COPY.format(id=2),
    "REPLACE INTO bookings " + COPY.format(id=2),
    "INSERT INTO bookings " + COPY.format(id=2)
    + " ON CONFLICT (id) DO UPDATE SET quantity = '999'",
    "INSERT INTO bookings " + COPY.format(id=4),
    "INSERT INTO bookings " + COPY.format(id="NULL"),
])
def test_direct_sql_cannot_change_bookings(book, sql):
    before = book.bookings()
    with closing(sqlite3.connect(book.path)) as db:
        with pytest.raises(sqlite3.IntegrityError, match="Buchungen"):
            db.execute(sql)
        db.commit()
    assert book.bookings() == before


def test_direct_sql_cannot_add_second_start(book):
    before = book.bookings()
    with closing(sqlite3.connect(book.path)) as db:
        with pytest.raises(sqlite3.IntegrityError):
            db.execute("INSERT INTO bookings SELECT 3, kind, time, pair, quantity, price, fee, "
                       "fee_currency, eur_rate, eur_source, eur_time FROM bookings WHERE id = 1")
        db.commit()
    assert book.bookings() == before


def test_concurrent_buys_cannot_overdraw(empty):
    empty.start(time=T0, quantity=D("250"), **RATE)
    count = 8
    barrier = threading.Barrier(count)
    results = []

    def buy():
        ledger = Ledger(empty.path)
        barrier.wait()
        try:
            ledger.buy(**trade())
            results.append("booked")
        except LedgerError as error:
            results.append(str(error))

    threads = [threading.Thread(target=buy) for _ in range(count)]
    for thread in threads:
        thread.start()
    for thread in threads:
        thread.join()

    assert len(results) == count
    assert results.count("booked") == 2  # 101 USDT each
    assert sum("Bestand reicht nicht" in result for result in results) == count - 2
    assert empty.balances() == {"USDT": D("48"), "BTC": D("2")}


def test_write_lock_is_held_while_checking(book, monkeypatch):
    """Deterministic proof: no other writer gets in between check and insert."""
    import myfuturetrade.ledger as module

    original = module._check_amounts
    blocked = []

    def check(earlier, booking):
        with closing(sqlite3.connect(book.path, timeout=0)) as other:
            try:
                other.execute("BEGIN IMMEDIATE")
            except sqlite3.OperationalError as error:
                blocked.append(str(error))
        original(earlier, booking)

    monkeypatch.setattr(module, "_check_amounts", check)
    book.buy(**trade())
    assert blocked == ["database is locked"]


def rate_case(ledger, kind, rate, amount=D("1")):
    """Return a callable booking `kind` with this rate; `amount` sizes the USDT flow."""
    values = {**RATE, "eur_rate": rate}
    if kind == "start":
        return lambda: ledger.start(time=T0, quantity=amount, **values)
    ledger.start(time=T0, quantity=D("1000"), **RATE)
    if kind == "buy":
        return lambda: ledger.buy(**trade(quantity=amount, price=D("1"), fee=D("0"),
                                          eur_rate=rate))
    ledger.buy(**trade(quantity=D("2"), price=D("1"), fee=D("0")))
    return lambda: ledger.sell(**trade(price=amount, fee=D("0"), eur_rate=rate))


KINDS = ["start", "buy", "sell"]


@pytest.mark.parametrize("kind", KINDS)
@pytest.mark.parametrize("rate", [
    D("0." + "8" * 49), D("8" * 25 + "." + "8" * 25), D("1E+49"), D("1E-49"),
], ids=["fraction", "both sides", "large", "small"])
def test_rate_with_50_digits_is_booked(empty, kind, rate):
    booking = rate_case(empty, kind, rate)()
    assert empty.bookings()[-1] == booking
    assert booking.eur_rate == rate


@pytest.mark.parametrize("kind", KINDS)
@pytest.mark.parametrize("rate", [
    D("0." + "8" * 50), D("8" * 25 + "." + "8" * 26), D("1E+50"), D("1E-50"),
    D("0." + "8" * 4999), D("1E+999999"),
], ids=["51 fraction", "51 both sides", "51 large", "51 small", "5000", "huge exponent"])
def test_rate_with_more_than_50_digits_is_rejected(empty, kind, rate):
    book_it = rate_case(empty, kind, rate)
    before = empty.bookings()
    with pytest.raises(LedgerError, match="Euro-Kurs hat mehr als 50 Stellen"):
        book_it()
    assert empty.bookings() == before


@pytest.mark.parametrize("kind", KINDS)
def test_inexact_euro_value_is_rejected(empty, kind):
    """971 digits of USDT times 40 digits of rate exceed the 1000 digits of exact()."""
    amount = D("1." + "0" * 969 + "1")
    book_it = rate_case(empty, kind, D("0." + "7" * 39), amount)
    before = empty.bookings()
    with pytest.raises(LedgerError, match="exakte Rechnung"):
        book_it()
    assert empty.bookings() == before


@pytest.mark.parametrize("kind", KINDS)
def test_long_amount_with_short_rate_is_booked(empty, kind):
    """Control for the test above: the amount alone is not the problem."""
    amount = D("1." + "0" * 969 + "1")
    booking = rate_case(empty, kind, D("2"), amount)()
    assert empty.bookings()[-1] == booking
