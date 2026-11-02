# Python

Contents: 1 Toolchain · 2 Commands · 3 Layout · 4 pyproject essentials · 5 Idioms · 6 Class pattern · 7 Async · 8 FastAPI · 9 AI / LLM apps · 10 Testing · 11 Logging

## 1. Toolchain

| Concern | Tool | Notes |
|---|---|---|
| Python | 3.14 default | Move to a newer minor once your key wheels (torch, etc.) ship for it |
| Packages, venv, Python install | **uv** | Never pip/poetry/conda in uv projects |
| Lint + format + import sort | **ruff** | Replaces black, isort, flake8, pyupgrade, bandit |
| Types | **pyright** (`pyright[nodejs]` dev dep, bundles Node) | Astral's `ty` is still 0.0.x beta; switch when it reaches 1.0 |
| Tests | **pytest** | |
| Settings | **pydantic-settings** | |
| HTTP API | **FastAPI** (`fastapi[standard]`) | |
| HTTP client | **httpx** | Already a FastAPI/SDK dependency |
| Git hooks | **prek** | Rust drop-in for pre-commit, same config file |

## 2. Commands

```bash
uv init --package --python 3.14 my-app   # src layout, installable, console script
uv add fastapi pydantic-settings         # runtime deps (creates .venv and uv.lock)
uv add --dev ruff "pyright[nodejs]" pytest
uv run python script.py                  # run anything inside the project env
uv run pytest -q
uv run ruff check --fix && uv run ruff format
uv run pyright
uv sync --locked                         # CI/Docker: install exactly the lockfile
uv lock --upgrade-package httpx          # targeted upgrade
uvx ruff check                           # one-off tool without adding it
```

`uv venv` is not needed: `uv add`/`uv sync`/`uv run` create and use `.venv` inside the project automatically. Never `source .venv/bin/activate` in scripts or docs; use `uv run`. Commit `uv.lock` and `.python-version`.

## 3. Layout

Use the **src layout** for anything with tests or a deploy (imports resolve against the installed package, not the CWD):

```
my-app/
├── pyproject.toml  uv.lock  .python-version  .env.example
├── src/my_app/
│   ├── __init__.py
│   ├── main.py        # composition root: create_app(), lifespan, run()
│   ├── config.py      # Settings
│   ├── llm.py         # one adapter per external system
│   └── api.py         # routes (split into features/ when >1 feature)
└── tests/
```

Grow by feature, not by layer:

```
src/my_app/features/chat/{routes.py, service.py, schemas.py}
src/my_app/features/billing/...
src/my_app/adapters/{llm.py, db.py}
```

Flat single-file scripts are fine for one-off tools: use `uv init --script tool.py` (PEP 723 inline deps) and `uv run tool.py`.

## 4. pyproject essentials

The scaffold appends this (see `assets/python-ai/pyproject-tools.toml`):

```toml
[tool.ruff]
line-length = 120
[tool.ruff.lint]
select = ["E","W","F","I","B","UP","SIM","C4","C90","RET","PTH","N","S","ASYNC","PL","RUF","ARG","ERA","T20","PERF","FAST"]
ignore = ["PLR2004"]
[tool.ruff.lint.per-file-ignores]
"tests/**" = ["S101", "ARG", "PLR2004"]
[tool.ruff.lint.mccabe]
max-complexity = 10

[tool.pyright]
include = ["src", "tests"]
typeCheckingMode = "strict"

[tool.pytest.ini_options]
addopts = ["-ra", "--strict-markers", "--strict-config"]
testpaths = ["tests"]
```

`ERA` bans commented-out code, `T20` bans `print` (use logging), `C90`/`PL` cap complexity and argument counts.

## 5. Idioms

- Modern typing: `list[str]`, `X | None`, `type UserId = int`, PEP 695 generics `def first[T](xs: list[T]) -> T`. No `typing.List`/`Optional`.
- Data: `@dataclass(slots=True, frozen=True)` for internal values; **pydantic models only at boundaries** (HTTP, LLM output, files, env).
- Enumerations: `enum.StrEnum`; fixed string sets in signatures: `Literal["a", "b"]`.
- Interfaces for fakes: `typing.Protocol` (structural), not ABCs.
- `pathlib.Path` over `os.path`; f-strings; `match` for structural branching; `functools.cache` for pure memoization; `itertools.batched` for chunking.
- Context managers (`with`, `async with`) for every resource with a lifetime.
- Avoid: mutable default args, `**kwargs` pass-through, star imports, module-level mutable state, `print`, broad `except Exception` without re-raise, `assert` for runtime checks (stripped with `-O`).

Lean vs bloated:

```python
# bloated
def get_active_user_emails(users):
    result = []
    for user in users:
        if user.is_active == True:
            result.append(user.email)
    return result

# lean
def active_emails(users: Iterable[User]) -> list[str]:
    return [u.email for u in users if u.is_active]
```

## 6. Class pattern (stateful unit)

```python
class InvoiceService:
    """Creates and sends invoices."""

    def __init__(self, db: Database, mailer: Mailer) -> None:
        self._db = db
        self._mailer = mailer

    async def send(self, invoice_id: InvoiceId) -> None:
        invoice = await self._db.get_invoice(invoice_id)
        if invoice is None:
            raise InvoiceNotFoundError(invoice_id)
        await self._mailer.send(invoice.customer_email, render_invoice(invoice))
```

`render_invoice` is a pure function, so it is a module-level function, not a method. The service is built once in `main.py` and injected; tests pass fakes for `Database` and `Mailer` (both `Protocol`s).

## 7. Async

- Use `async` for I/O-bound services (APIs, LLM calls). Keep CPU-bound code sync; offload with `asyncio.to_thread` or a process pool.
- Concurrency: `async with asyncio.TaskGroup() as tg:` (not bare `gather` without error handling). Bound fan-out with `asyncio.Semaphore`.
- Create long-lived clients (`httpx.AsyncClient`, SDK clients, DB pools) once in the lifespan and close them on shutdown.
- Never call blocking I/O (`requests`, `time.sleep`, sync DB drivers) inside async code; ruff's `ASYNC` rules catch most cases.

## 8. FastAPI

- `create_app()` factory plus `lifespan` context manager that builds adapters and stores them on `app.state`. Tests call `create_app(fake_deps)`.
- Dependencies with `Annotated`: `LLMDep = Annotated[LLM, Depends(get_llm)]`.
- One `APIRouter` per feature; request/response models per endpoint (`response_model` is inferred from the return type).
- Validation errors return 422 automatically; map domain errors to HTTP in one exception handler, not in every route.
- `async def` routes only when everything inside is async; otherwise plain `def` (FastAPI runs it in a thread pool).
- Dev: `uv run fastapi dev src/my_app/main.py`. Prod: `uvicorn my_app.main:app --host 0.0.0.0` behind a proxy; scale with replicas, not `--workers` inside containers.

## 9. AI / LLM apps

- One `LLMClient` adapter class wraps the provider SDK (built once, injected). Routes and services depend on a small `LLM` Protocol, so tests use a fake and providers can change in one file.
- Use the official SDK's built-in retries and timeouts (`max_retries`, `timeout`); don't write your own retry loop.
- Model names, token limits and temperatures come from settings, never hard-coded in call sites.
- Structured output: define a pydantic model and validate the model's JSON against it at the adapter boundary.
- Prompts are module-level constants or files in `prompts/`; keep user content out of system prompts; treat tool/LLM output as untrusted input.
- Stream long responses (`StreamingResponse` / SSE) instead of blocking.
- Log model, latency and token usage per call; never log full prompts containing user data.
- Need agents, tools or RAG? Ask the user which framework (official SDK tool loops, pydantic-ai, LangGraph, LlamaIndex) before adding one; start with the plain SDK.

## 10. Testing

```python
def test_chat_returns_model_reply(client: TestClient) -> None:
    res = client.post("/chat", json={"message": "hi"})
    assert res.status_code == 200
    assert res.json() == {"reply": "echo: hi"}
```

- Fixtures in `tests/conftest.py`; build the app with fakes there.
- `@pytest.mark.parametrize` for input tables instead of copy-pasted tests.
- Async tests: prefer testing async code through `TestClient`; add `pytest-asyncio` (`asyncio_mode = "auto"`) only when you test coroutines directly.
- Integration tests against real services go in `tests/integration/`, marked and skipped without the service.

## 11. Logging

Configure once in `main.py` (`logging.basicConfig(level=settings.log_level, format=...)`); modules use `log = logging.getLogger(__name__)`. Switch to JSON output (e.g. `python-json-logger` or structlog) when logs go to an aggregator. Use `log.exception(...)` inside `except` to keep the traceback.
