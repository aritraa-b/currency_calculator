# currency_calculator

[![CI](https://github.com/aritraa-b/currency_calculator/actions/workflows/ci.yml/badge.svg)](https://github.com/aritraa-b/currency_calculator/actions/workflows/ci.yml)

A small command-line tool that converts an amount in **Indian rupees (INR)** into
any of 53 other currencies. One of my first Python projects, later tidied up
with input validation, tests and CI.

> **Note:** the rates in `currencyData.txt` are a fixed snapshot from late 2022
> (about 82 INR per US dollar). They are not live exchange rates.

## Run it

Needs Python 3.10 or newer; no packages to install.

```bash
python3 currency_calculator.py
```

```text
Enter the amount in INR: 1,500
...
Currency to convert to: us dollar

1,500.00 INR = 18.29 US Dollar
```

- Amounts can include commas and decimals; invalid input is asked again.
- Currency names are matched without regard to upper/lower case.

## Tests

```bash
python3 -m unittest -v
```

The tests also check the data file itself: every rate must agree with its
inverse column, which is how a mis-formatted line (Romanian leu) was found and
fixed.

## Data format

Each line of `currencyData.txt`:

```text
<currency name> TAB <units per 1 INR> TAB <INR per 1 unit>
```
