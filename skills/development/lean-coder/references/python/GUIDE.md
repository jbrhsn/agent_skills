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

## Boundary and ownership decisions

Use the documentation for the project's supported interpreter; links below establish mechanisms, not a requirement to upgrade Python or add dependencies.

| Trigger | Implementation decision | Discriminating check |
|---|---|---|
| Large/unbounded input feeds async work | Bound pending items as well as active requests. A semaphore does not bound the number of tasks created before they acquire it. Use bounded batches or owned workers with a positive-capacity queue; awaited production must respect capacity. Define worker failure/shutdown so the producer cannot remain stranded. This design follows [queue backpressure semantics](https://docs.python.org/3.11/library/asyncio-queue.html#asyncio.Queue). | Hold consumers, feed beyond capacity, and assert producer progress pauses. Inject worker failure and assert owned work terminates within the test's budget. |
| JSON/configuration crosses a typed API | Validate required fields, runtime types, ranges and unknown-field policy before effects; annotations/casts are not runtime validation. If the contract requires strict interoperable JSON, decide duplicate-key/nonfinite-number behavior explicitly; finite-only output uses `allow_nan=False`. Preserve established compatibility instead of universally rejecting unknown fields. See [typing](https://docs.python.org/3.11/library/typing.html) and [JSON interoperability](https://docs.python.org/3.11/library/json.html#standard-compliance-and-interoperability). | Wrong types, absent fields and range violations produce the expected error with no downstream effect; add duplicate keys/`NaN` where the JSON contract governs them. |
| Conditional resource acquisition or early stream exit | Register cleanup when acquiring each owned resource. Use `ExitStack`/`AsyncExitStack` for dynamic acquisitions; close an owned async generator on early exit using supported `aclosing` (3.10+) or explicit `try/finally`. Borrowed resources remain the caller's responsibility unless ownership transfers. See [contextlib ownership tools](https://docs.python.org/3.11/library/contextlib.html). | Fail acquisition two and assert resource one closes; break an owned stream after one item and assert cleanup before returning. |
| Parsing/dependency failures become domain errors | Catch the expected exception around the smallest failing operation. Keep unrelated computation outside the handler; preserve a useful cause with `raise DomainError(...) from exc`. Logging/cleanup alone must not suppress failure. See [exception handling and chaining](https://docs.python.org/3.11/tutorial/errors.html#exception-chaining). | Expected failure translates with its cause; an injected programming error remains a failure rather than becoming valid-looking input or success. |
| Function/object defaults contain mutable data | Allocate per call/instance unless sharing is intentional: construct from an absent optional argument, or use a dataclass `field(default_factory=...)`. Do not mutate borrowed input without an API contract. See [function defaults](https://docs.python.org/3.11/tutorial/controlflow.html#default-argument-values) and [dataclass factories](https://docs.python.org/3.11/library/dataclasses.html#default-factory-functions). | Mutate one default-backed call/instance and assert another is unchanged; compare borrowed input before and after. |

Choose child-task failure semantics deliberately. On supported Python 3.11+, `TaskGroup` offers owned sibling cancellation/waiting after a child's non-cancellation failure; ordinary `gather()` does not automatically cancel other awaitables when one raises. Older supported runtimes need an explicit compatible ownership/cleanup strategy. Test a failed child with a still-running sibling and observe the intended completion/cleanup rather than merely catching the first exception. See [task groups and gathering](https://docs.python.org/3.11/library/asyncio-task.html#task-groups).

## Security and correctness

Parameterize SQL and pass subprocess arguments as lists with shell execution disabled unless explicitly required and safely handled. Avoid evaluating or deserializing executable content from untrusted input. Validate paths, archive extraction destinations, input sizes, and tool arguments. Generate security tokens with cryptographic randomness.

For AI/ML integrations, treat model output as untrusted, validate tool actions against permissions, bound cost/time/retries, and record model/data/configuration versions. Seeds alone do not prove reproducibility. Scope caches by model, configuration, content, and tenant permissions.

## Verification

Inject clocks or clients where determinism helps. Test pure logic with representative edge cases and external boundaries with integration tests or appropriate fakes. Use the repository's configured test, lint, and typing tools. For pipelines, also read [data engineering](../data-engineering/GUIDE.md).

Keep doubles faithful to the replaced API: patch where the code looks up the name, use safe autospecced interfaces or contract-faithful fakes, and avoid creating nonexistent methods to satisfy a test. For async dependencies, assert awaiting and arguments plus actual output/effects; a call assertion alone misses a forgotten `await`. Autospec introspection can execute descriptors and may miss dynamic attributes, so choose a safe interface/fake when needed. A wrong method/signature, removed await, or wrong response must each make the relevant test fail. See [mock specifications, patching, and AsyncMock](https://docs.python.org/3.11/library/unittest.mock.html).
