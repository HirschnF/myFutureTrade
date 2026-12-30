"""FIFO allocation of outflows to inflows, per coin and for USDT.

Calculated from the ledger on demand and never stored.
"""

from collections import defaultdict, deque
from dataclasses import dataclass
from decimal import Decimal

from myfuturetrade.ledger import exact


@dataclass(frozen=True)
class Allocation:
    """Part of an outflow and the inflow it came from, both as booking numbers."""

    currency: str
    outflow_id: int
    inflow_id: int
    quantity: Decimal


def allocate(bookings):
    """Allocate every outflow to the oldest inflows, ordered by booking number."""
    lots = defaultdict(deque)  # currency -> [inflow_id, remaining quantity]
    result = []
    with exact():
        for booking in sorted(bookings, key=lambda b: b.id):
            if booking.outflow:
                currency, missing = booking.outflow
                queue = lots[currency]
                while missing > 0:
                    if not queue:
                        raise ValueError(
                            f"Buchung {booking.id}: Abgang ohne Zugang in {currency}")
                    lot = queue[0]
                    part = min(lot[1], missing)
                    result.append(Allocation(currency, booking.id, lot[0], part))
                    missing -= part
                    lot[1] -= part
                    if lot[1] == 0:
                        queue.popleft()
            currency, amount = booking.inflow
            lots[currency].append([booking.id, amount])
    return result
