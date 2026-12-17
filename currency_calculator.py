"""Convert an amount in Indian rupees (INR) into another currency.

Rates come from currencyData.txt, a fixed snapshot (about 82 INR per US dollar,
late 2022). They are not live exchange rates.

Each line of the data file is:  <currency name> TAB <units per 1 INR> TAB <INR per unit>
"""

import re
import sys
from pathlib import Path

DATA_FILE = Path(__file__).with_name("currencyData.txt")


def load_rates(path=DATA_FILE):
    """Return {currency name: units of that currency per 1 INR}."""
    rates = {}
    for line_number, line in enumerate(Path(path).read_text(encoding="utf-8").splitlines(), start=1):
        if not line.strip():
            continue
        # Tabs separate the columns; tolerate runs of 2+ spaces as well.
        fields = re.split(r"\t+| {2,}", line.strip())
        if len(fields) < 2:
            raise ValueError(f"{path}, line {line_number}: expected a name and a rate")
        name, rate = fields[0].strip(), float(fields[1])
        if rate <= 0:
            raise ValueError(f"{path}, line {line_number}: rate must be positive")
        rates[name] = rate
    return rates


def find_currency(rates, query):
    """Case-insensitive lookup; returns the exact currency name or None."""
    wanted = query.strip().casefold()
    return next((name for name in rates if name.casefold() == wanted), None)


def convert(amount_inr, rate):
    """Convert an INR amount using a units-per-INR rate."""
    return amount_inr * rate


def parse_amount(text):
    """Parse a non-negative amount such as '1500' or '1,500.50'; returns None if invalid."""
    try:
        amount = float(text.replace(",", "").strip())
    except ValueError:
        return None
    if amount < 0 or amount != amount or amount == float("inf"):  # reject negatives, NaN, inf
        return None
    return amount


def main(input_fn=input, output_fn=print, rates=None):
    rates = rates if rates is not None else load_rates()

    amount = None
    while amount is None:
        amount = parse_amount(input_fn("Enter the amount in INR: "))
        if amount is None:
            output_fn("Please enter a non-negative number, for example 1500 or 1,500.50.")

    output_fn("\nAvailable currencies:")
    for name in sorted(rates):
        output_fn(f"  {name}")

    currency = None
    while currency is None:
        currency = find_currency(rates, input_fn("\nCurrency to convert to: "))
        if currency is None:
            output_fn("Not in the list. Type the name as shown, for example: US Dollar")

    result = convert(amount, rates[currency])
    output_fn(f"\n{amount:,.2f} INR = {result:,.2f} {currency}")
    return result


if __name__ == "__main__":
    try:
        main()
    except (KeyboardInterrupt, EOFError):
        print()
        sys.exit(1)
