# Agent guidance

## Testing

- SDK static: `cd sdk && poetry check --lock && poetry run black --check --quiet . && poetry run isort --check-only --quiet chatfaq_sdk examples` (timeout 120s).
- SDK tests: `cd sdk && poetry run python -m unittest discover -s tests -p 'test_*.py' -q` (5 tests, ~4s; timeout 60s; Python 3.14).
- SDK package: `cd sdk && poetry build` (~7s; timeout 120s); validate the wheel from an isolated Python 3.14 environment.
- RAG tests: `cd chat_rag && poetry run python -m unittest discover -s tests -p 'test_*.py' -q` (6 tests, ~5s; timeout 120s).
- Back unit tests: `cd back && poetry run python manage.py test back.apps --noinput -v 0` (9 tests, ~14s; timeout 300s). Use only a verified local test database; never reuse an environment URL from another checkout.
- Widget static: `cd widget && pnpm check` (~4s; timeout 180s).
- Widget tests: `cd widget && pnpm test` (42 tests, ~4s; timeout 60s).
- Widget package: `cd widget && pnpm run package` (~2s; timeout 300s), then validate package entry points and `npm pack --dry-run --json`.
- Widget app build: `cd widget && pnpm run build` (~7s; timeout 300s).
- Front tests: `cd front && pnpm test` (7 tests, ~2s; timeout 60s).
- Front static: `cd front && pnpm check` (~4s; timeout 180s).
- Front build: `cd front && pnpm run build` (builds/copies widget first; ~8s; timeout 300s).
- Always redirect output to a temporary file; stay quiet on success and show only relevant failure excerpts.
- Last measured (widget and Front): 2026-12-18.
