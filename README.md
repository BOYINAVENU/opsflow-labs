# OpsFlow Labs

Reliable automation blueprints for agencies and small businesses.

**Status:** Early development. No paid product has been released or independently validated.

## Open-source tool

[Feed Diff](feed-diff/) checks product prices across two CSV exports by variant ID. It reports missing items, currency differences and price mismatches. Run it offline with Python 3.10+ or use JSON output in a batch job.

```sh
cd feed-diff
python3 feed_diff.py examples/feed.csv examples/store.csv
```

The fictional example returns exit code 1 for four differences across five variants. See the [input format, tests and contribution guide](feed-diff/README.md). The [MIT license](feed-diff/LICENSE) applies only to the `feed-diff/` directory.

## Website
The landing page is in [index.html](index.html). Once GitHub Pages is enabled for the main branch and root directory, it can be served as a static website.

## Free sample
- [Error Alert Starter](samples/error-alert-workflow.json)
- [Sample setup instructions](samples/README.md)

## Planned first product
**Agency Automation Reliability Kit** — n8n workflow blueprints for intake, validation, human-reviewed proposal drafting, error visibility, and safe recovery. These features are planned, not yet shipped.

## Security
Never commit API keys, tokens, customer data, paid distribution files, or credentials to this public repository. Review imported workflows before enabling them.

## Contact
opsflowlabs@gmail.com

OpsFlow Labs is an independent project and is not affiliated with n8n.
