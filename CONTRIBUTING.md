# Contributing

Issues and pull requests are welcome, especially when the Portal changes (a page moved, a field renamed, a new
limit, a new trap in a form).

- Describe what you saw on the Portal and when; screenshots without personal data help.
- Keep the skill generic: no organisation's own data in this repository.
- Keep `scripts/euft.py` on the Python standard library; `pif.py` may use Playwright only for the PDF.
- Run the tests: `python -m unittest discover -s tests -v`.
- Writing style: plain British English, no em dashes, no marketing superlatives.
- Never commit EU Login credentials, cookies or anything read from a logged-in page.
