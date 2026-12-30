"""Append-only ledger of one simulated MEXC spot account.

Amounts are exact decimals, times are UTC. Nothing is ever rounded: a booking
whose balances could not be calculated exactly is rejected.
"""

import sqlite3
from contextlib import closing, contextmanager
from dataclasses import dataclass
from datetime import datetime, timezone
from decimal import (
    Context, Decimal, DivisionByZero, Inexact, InvalidOperation, Overflow, localcontext,
)
from pathlib import Path

QUOTE = "USDT"
# Longest euro rate, digits before and after the point together.
MAX_RATE_DIGITS = 50
START, BUY, SELL = "start", "buy", "sell"
DEFAULT_PATH = Path(__file__).resolve().parents[1] / "data" / "handelsbuch.sqlite3"

# The insert trigger also stops INSERT OR REPLACE: the delete implied by REPLACE
# does not fire delete triggers unless recursive_triggers is switched on.
SCHEMA = (
    """
    CREATE TABLE IF NOT EXISTS bookings (
        id INTEGER PRIMARY KEY,
        kind TEXT NOT NULL CHECK (kind IN ('start', 'buy', 'sell')),
        time TEXT NOT NULL,
        pair TEXT,
        quantity TEXT NOT NULL,
        price TEXT,
        fee TEXT,
        fee_currency TEXT,
        eur_rate TEXT NOT NULL,
        eur_source TEXT NOT NULL,
        eur_time TEXT NOT NULL,
        CHECK ((id = 1) = (kind = 'start')),
        CHECK ((kind = 'start') = (pair IS NULL)),
        CHECK ((kind = 'start') = (price IS NULL)),
        CHECK ((kind = 'start') = (fee IS NULL)),
        CHECK ((kind = 'start') = (fee_currency IS NULL))
    )
    """,
    """
    CREATE TRIGGER IF NOT EXISTS bookings_no_update BEFORE UPDATE ON bookings
    BEGIN SELECT RAISE(ABORT, 'Buchungen sind unveränderlich'); END
    """,
    """
    CREATE TRIGGER IF NOT EXISTS bookings_no_delete BEFORE DELETE ON bookings
    BEGIN SELECT RAISE(ABORT, 'Buchungen sind unveränderlich'); END
    """,
    """
    CREATE TRIGGER IF NOT EXISTS bookings_append_only BEFORE INSERT ON bookings
    WHEN NEW.id IS NOT (SELECT COALESCE(MAX(id), 0) + 1 FROM bookings)
    BEGIN SELECT RAISE(ABORT, 'Buchungen werden nur fortlaufend ergänzt'); END
    """,
)

COLUMNS = (
    "id, kind, time, pair, quantity, price, fee, fee_currency, eur_rate, eur_source, eur_time"
)


class LedgerError(ValueError):
    """A booking was rejected, the ledger is unchanged."""


def exact():
    """Decimal context that raises Inexact instead of rounding."""
    return localcontext(
        Context(prec=1000, traps=[Inexact, InvalidOperation, DivisionByZero, Overflow])
    )


@dataclass(frozen=True)
class Booking:
    """One ledger entry. `eur_rate` is the price of 1 USDT in euros."""

    id: int
    kind: str
    time: datetime
    pair: str | None
    quantity: Decimal
    price: Decimal | None
    fee: Decimal | None
    fee_currency: str | None
    eur_rate: Decimal
    eur_source: str
    eur_time: datetime

    @property
    def coin(self):
        """Traded coin, None for the starting balance."""
        return self.pair[: -len(QUOTE)] if self.pair else None

    @property
    def inflow(self):
        """(currency, net amount) added to the account."""
        with exact():
            if self.kind == START:
                return QUOTE, self.quantity
            if self.kind == SELL:
                return QUOTE, self.quantity * self.price - self.fee
            if self.fee_currency == self.coin:
                return self.coin, self.quantity - self.fee
            return self.coin, self.quantity

    @property
    def outflow(self):
        """(currency, total amount) taken from the account, None for the start."""
        with exact():
            if self.kind == START:
                return None
            if self.kind == SELL:
                return self.coin, self.quantity
            cost = self.quantity * self.price
            return QUOTE, cost + self.fee if self.fee_currency == QUOTE else cost


def balances(bookings):
    """Balance per currency after the given bookings, including zero balances."""
    result = {}
    with exact():
        for booking in bookings:
            if booking.outflow:
                currency, amount = booking.outflow
                result[currency] = result.get(currency, Decimal(0)) - amount
            currency, amount = booking.inflow
            result[currency] = result.get(currency, Decimal(0)) + amount
    return result


class Ledger:
    """The ledger file. Every call uses its own connection, so threads may share it."""

    def __init__(self, path=DEFAULT_PATH):
        self.path = Path(path)
        self.path.parent.mkdir(parents=True, exist_ok=True)
        with self._transaction() as db:
            for statement in SCHEMA:
                db.execute(statement)

    def start(self, *, time, quantity, eur_rate, eur_source, eur_time):
        """Book the starting balance in USDT. Must be the first booking."""
        return self._book(START, time, None, quantity, None, None, None,
                          eur_rate, eur_source, eur_time)

    def buy(self, *, time, pair, quantity, price, fee, fee_currency,
            eur_rate, eur_source, eur_time):
        """Book a purchase. The fee is in USDT or in the bought coin."""
        return self._book(BUY, time, pair, quantity, price, fee, fee_currency,
                          eur_rate, eur_source, eur_time)

    def sell(self, *, time, pair, quantity, price, fee, fee_currency,
             eur_rate, eur_source, eur_time):
        """Book a sale. The fee is in USDT."""
        return self._book(SELL, time, pair, quantity, price, fee, fee_currency,
                          eur_rate, eur_source, eur_time)

    def bookings(self):
        """All bookings in order of their number."""
        with closing(self._connect()) as db:
            return _read(db)

    def balances(self):
        """Current balance per currency."""
        return balances(self.bookings())

    def _connect(self):
        # isolation_level=None: transactions are opened explicitly below.
        return sqlite3.connect(self.path, timeout=30, isolation_level=None)

    @contextmanager
    def _transaction(self):
        with closing(self._connect()) as db:
            # Take the write lock before reading, so checks cannot go stale.
            db.execute("BEGIN IMMEDIATE")
            try:
                yield db
                db.execute("COMMIT")
            except BaseException:
                if db.in_transaction:
                    db.execute("ROLLBACK")
                raise

    def _book(self, kind, time, pair, quantity, price, fee, fee_currency,
              eur_rate, eur_source, eur_time):
        time = _utc(time, "Zeitpunkt")
        _positive(quantity, "Menge")
        if kind != START:
            _check_pair(pair)
            _positive(price, "Preis")
            _check_fee(kind, pair, fee, fee_currency)
        _positive(eur_rate, "Euro-Kurs")
        _check_rate_length(eur_rate)
        if not isinstance(eur_source, str) or not eur_source.strip():
            raise LedgerError("Quelle des Euro-Kurses fehlt")
        eur_time = _utc(eur_time, "Kurszeit")
        if eur_time > time:
            raise LedgerError("Kurszeit liegt nach dem Handelszeitpunkt")

        with self._transaction() as db:
            earlier = _read(db)
            booking = Booking(len(earlier) + 1, kind, time, pair, quantity, price, fee,
                              fee_currency, eur_rate, eur_source, eur_time)
            _check_sequence(earlier, booking)
            _check_amounts(earlier, booking)
            db.execute(f"INSERT INTO bookings ({COLUMNS}) VALUES (?,?,?,?,?,?,?,?,?,?,?)",
                       _to_row(booking))
        return booking


def _check_pair(pair):
    if (not isinstance(pair, str) or not pair.isalnum() or pair != pair.upper()
            or not pair.endswith(QUOTE) or pair in (QUOTE, QUOTE * 2)):
        raise LedgerError(f"Handelspaar muss wie BTCUSDT aussehen: {pair!r}")


def _check_fee(kind, pair, fee, fee_currency):
    if _amount(fee, "Gebühr") < 0:
        raise LedgerError("Gebühr darf nicht negativ sein")
    allowed = (QUOTE, pair[: -len(QUOTE)]) if kind == BUY else (QUOTE,)
    if fee_currency not in allowed:
        raise LedgerError(f"Gebühr nur in {' oder '.join(allowed)}, nicht in {fee_currency!r}")


def _check_rate_length(rate):
    # Count the digits of the written-out number without building the string,
    # which would be huge for an exponent like 1E+999999.
    _, digits, exponent = rate.as_tuple()
    if max(len(digits) + exponent, 1) + max(-exponent, 0) > MAX_RATE_DIGITS:
        raise LedgerError(f"Euro-Kurs hat mehr als {MAX_RATE_DIGITS} Stellen")


def _check_sequence(earlier, booking):
    if booking.kind == START and earlier:
        raise LedgerError("Startguthaben ist nur als erste Buchung erlaubt")
    if booking.kind != START and not earlier:
        raise LedgerError("Die erste Buchung muss das Startguthaben sein")
    if earlier and booking.time < earlier[-1].time:
        raise LedgerError("Zeitpunkt liegt vor der letzten Buchung")


def _check_amounts(earlier, booking):
    try:
        if booking.inflow[1] <= 0:
            raise LedgerError("Gebühr braucht den ganzen Zugang auf")
        if booking.outflow:
            currency, amount = booking.outflow
            available = balances(earlier).get(currency, Decimal(0))
            if amount > available:
                raise LedgerError(
                    f"Bestand reicht nicht: {amount} {currency} nötig, {available} vorhanden")
        balances([*earlier, booking])
        # The tax report needs the euro value of the USDT side, so it must be exact too.
        usdt = booking.outflow if booking.kind == BUY else booking.inflow
        with exact():
            usdt[1] * booking.eur_rate
    except (Inexact, Overflow) as error:
        raise LedgerError("Beträge haben zu viele Stellen für eine exakte Rechnung") from error


def _amount(value, name):
    if not isinstance(value, Decimal):
        raise LedgerError(f"{name} muss ein Decimal sein, nicht {type(value).__name__}")
    if not value.is_finite():
        raise LedgerError(f"{name} muss eine endliche Zahl sein")
    return value


def _positive(value, name):
    if _amount(value, name) <= 0:
        raise LedgerError(f"{name} muss größer als null sein")


def _utc(value, name):
    if not isinstance(value, datetime):
        raise LedgerError(f"{name} fehlt oder ist keine Zeitangabe")
    if value.utcoffset() is None:
        raise LedgerError(f"{name} braucht eine Zeitzone")
    return value.astimezone(timezone.utc)


def _to_row(booking):
    def text(value):
        return None if value is None else str(value)

    return (booking.id, booking.kind, booking.time.isoformat(), booking.pair,
            text(booking.quantity), text(booking.price), text(booking.fee),
            booking.fee_currency, text(booking.eur_rate), booking.eur_source,
            booking.eur_time.isoformat())


def _read(db):
    def number(value):
        return None if value is None else Decimal(value)

    return [
        Booking(id_, kind, datetime.fromisoformat(time), pair, number(quantity), number(price),
                number(fee), fee_currency, number(eur_rate), eur_source,
                datetime.fromisoformat(eur_time))
        for (id_, kind, time, pair, quantity, price, fee, fee_currency, eur_rate, eur_source,
             eur_time) in db.execute(f"SELECT {COLUMNS} FROM bookings ORDER BY id")
    ]
