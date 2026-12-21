# Feed Diff

Compare a product feed with a storefront export before publishing a price change.
The tool joins rows by variant ID, so a sale on a large jacket cannot hide a
price error on the medium. It runs locally using only the Python standard library.

## Try it

From this directory, run the following commands with Python 3.10 or newer.

```sh
python3 feed_diff.py examples/feed.csv examples/store.csv
```

The example intentionally returns exit code 1. Prices on the left come from
the feed. Prices on the right come from the store.

```text
1 of 5 variants match
"belt" missing_from_store 12.00 USD -> -
"hat" currency_mismatch 20.00 USD -> 20.00 CAD
"jacket-L" price_mismatch 49.00 USD -> 39.00 USD
"scarf" missing_from_feed - -> 10.00 USD
```

To check a clean run, compare the store file with itself.

```sh
python3 feed_diff.py examples/store.csv examples/store.csv --json
```

## Prepare your exports

Use UTF-8 comma-separated files with a header. Choose the same market, time
window and tax treatment for both exports. Put the effective selling price in
`price` after applying any active sale. Other fields such as `sale_price`
are ignored. See [feed.csv](examples/feed.csv) and [store.csv](examples/store.csv).

| Column | Format |
| --- | --- |
| id | One unique ID per variant. Case and leading zeros matter. Outer spaces are trimmed. |
| price | Nonnegative decimal with a period and no thousands separator. Use `49.00 USD` or supply `49.00` with a currency column. |
| currency | Three letters, required when price omits the currency. Codes are compared in uppercase. |

The tool checks currency formatting only. It does no conversion or rounding.
It reads both snapshots into memory and never fetches live pages. Confirm each
finding against the actual variant before changing a listing. A match alone
cannot establish marketplace approval.

## Use in a batch job

```sh
python3 feed_diff.py /path/to/feed.csv /path/to/store.csv --json > report.json
```

| Exit | Meaning | Action |
| --- | --- | --- |
| 0 | All IDs, amounts and currencies agree | Continue the job |
| 1 | Differences found | Read the sorted `issues` array and review each ID |
| 2 | Invalid or unreadable input | Check stderr, correct the exports and run again |

JSON contains `checked` (unique IDs across both files), `matched` and `issues`.
Each issue includes `id`, `issue`, `feed` and `store`. A missing side is null.
Keep reports private because they include product identifiers and prices.

## Contribute

Run `python3 -m unittest -v` from this directory. For a bug report, include
two minimal fictional CSV inputs, the Python version and expected output.
For a change, include a regression test. Keep real exports outside the repository.

The [MIT license](LICENSE) covers this directory only.
