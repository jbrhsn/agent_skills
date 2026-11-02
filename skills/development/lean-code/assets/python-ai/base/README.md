# __NAME__

FastAPI service with an injected LLM client.

## Run

```bash
cp .env.example .env                         # fill in LLM_API_KEY / LLM_MODEL
uv run fastapi dev src/__PKG__/main.py       # http://127.0.0.1:8000/docs
uv run __NAME__                              # production-style start
```

## Develop

```bash
uv add <package>          # runtime dependency
uv add --dev <package>    # dev dependency
uv run pytest             # tests
uv run ruff check --fix && uv run ruff format
uv run pyright            # types
uv run prek install       # git hooks (once per clone)
```

## Layout

- `src/__PKG__/main.py`: composition root (`create_app`, lifespan)
- `src/__PKG__/config.py`: settings from env
- `src/__PKG__/llm.py`: provider adapter (`LLMClient`) behind the `LLM` protocol
- `src/__PKG__/api.py`: routes; split into `features/<name>/` as the app grows
- `tests/`: tests use `FakeLLM`, no network

## Docker

```bash
docker build -t __NAME__ .
docker run --env-file .env -p 8000:8000 __NAME__
```
