# Python

Use the project's supported Python version, local `.venv`, lockfile, and established libraries. Check the existing interpreter against the project's and helper's version requirements before execution. Run top-level Python through `uv run` with the target project's interpreter, for example `uv run --python /absolute/project/.venv/bin/python python /path/to/script.py`; invoking `python` as the command prevents a helper's PEP 723 metadata from selecting an isolated script environment. If `.venv` is absent, select the declared supported version with `uv venv --python <supported-version> /absolute/project/.venv` and install declared dependencies using the project's existing workflow. An incompatible existing environment needs a deliberate repair or a separate local validation environment, not an automatic overwrite. Obtain confirmation before installing uv if missing.

Before running newly authored Python, write a reusable `.py` file under `/absolute/project/.temp/`. Do not use `python -c`, stdin, or an executable heredoc for generated program source. A Python child process may use `sys.executable` only when its parent was launched through the required project-local `uv run` command.

## Design and resource use

### Worked corrections

| Trigger | Incorrect approach | Correction criteria | Discriminating check |
|---|---|---|---|
| Only `None` means missing | `value or fallback` replaces zero/false/empty text | Test identity with `None`; preserve all contract-valid falsy values | Assert exact results for `None`, `0`, `False`, `""`, and ordinary input |
| Input may be a generator | Traverse it to count, then traverse again for output | Use a single pass, or materialize once only when the size bound permits it | Feed a one-shot generator and compare complete output, not just count |
| A task can be cancelled during I/O | Broadly catch failure and retry, or leave child tasks unobserved | Preserve cancellation and own child completion/cleanup; remote effects follow their replay contract | Cancel at a controlled await; assert cleanup and no unintended local retry, then resolve any ambiguous remote effect separately |

Prefer straightforward functions, dataclasses, and context managers when they fit. Preserve useful types and abstractions; validate runtime data at trust boundaries. Keep I/O separable from transformations without requiring every function to be pure.

Use streaming/chunked reads for unbounded inputs and bound concurrent requests. Async code must not block the event loop with synchronous I/O or CPU-heavy work; choose threads, processes, batching, or async clients based on the workload. Set network deadlines and connection limits; close clients and propagate cancellation.

Give created tasks an owner that awaits completion and observes failures. Use structured task groups where supported and appropriate; use `finally` or context managers for cleanup, and propagate `CancelledError` after cleanup when caught. Cancelling an await does not necessarily stop a worker thread or undo remote I/O. See the supported version of [asyncio task guidance](https://docs.python.org/3/library/asyncio-task.html).

Vectorize dataframe operations where semantics and memory permit; do not assume all row iteration is a defect. Check nulls, decimal precision, timezones, and implicit dtype coercion. Profile before replacing clear loops with clever expressions.

Distinguish missing values from valid falsy values such as zero, `False`, and an empty string. If accepting an iterable, do not assume it can be traversed twice; test a generator as well as a sequence. For exact decimal quantities, preserve precision at ingestion instead of converting through binary floats. Use timezone-aware instants for cross-system timestamps and monotonic clocks for elapsed deadlines.

## Security and correctness

Parameterize SQL and pass subprocess arguments as lists with shell execution disabled unless explicitly required and safely handled. Avoid evaluating or deserializing executable content from untrusted input. Validate paths, archive extraction destinations, input sizes, and tool arguments. Generate security tokens with cryptographic randomness.

For AI/ML integrations, treat model output as untrusted, validate tool actions against permissions, bound cost/time/retries, and record model/data/configuration versions. Seeds alone do not prove reproducibility. Scope caches by model, configuration, content, and tenant permissions.

## Verification

Inject clocks or clients where determinism helps. Test pure logic with representative edge cases and external boundaries with integration tests or appropriate fakes. Use the repository's configured test, lint, and typing tools. For pipelines, also read [data engineering](../data-engineering/GUIDE.md).
