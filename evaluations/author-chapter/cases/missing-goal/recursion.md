# Recursion: Navigating and Transforming Nested Data in Python

Most Python programs process flat collections using familiar `for` loops or comprehensions. However, real-world data rarely stays flat: API payloads, configuration trees, Abstract Syntax Trees (ASTs), and file systems present nested hierarchies where structures branch into further structures of unpredictable depth. When you cannot predict how many levels deep a dictionary or list goes, hardcoding nested loops breaks down immediately.

Recursion solves this by allowing a function to delegate smaller subproblems to fresh invocations of itself. In this chapter, you will learn how recursive dispatch models hierarchical data, how the Python runtime manages call stack frames, how to extract and aggregate values across nested JSON structures, and how to assess the operational limits of recursion in Python.

## Why Flat Loops Fail on Hierarchical Data

Consider parsing a configuration file or a response from an external REST API. If the payload guarantees a fixed depth—such as a dictionary of user objects where each user contains a list of address strings—a nested loop like `for user in data.values(): for addr in user['addresses']:` works reliably.

The breakdown occurs when the nesting depth is dynamic or self-referential. A comment on a discussion board can have child comments, each of which can have further child comments. A JSON structure might store an organization hierarchy where a manager node contains direct reports, who in turn contain their own teams. Writing loops for this without recursion requires maintaining an explicit queue or stack data structure in memory to track unvisited nodes.

Recursion provides a natural mental and syntactic alignment for hierarchical structures because a tree node is structurally identical to the root of a smaller subtree. By defining what to do with a single scalar value (the base case) and how to traverse a container (the recursive step), the function handles trees of depth 2 or depth 200 with the exact same logic.

## The Anatomy of a Recursive Function: Base Cases and Return Bubbling

A reliable recursive function in Python requires two core components and an understanding of how data returns across stack frames:

1. **The Base Case (Termination Condition):** The condition where the function stops calling itself and returns a concrete value directly. Without an achievable base case, the function triggers endless calls until raising `RecursionError`.
2. **The Recursive Step (Decomposition):** The branch where the function breaks the current input into smaller pieces and calls itself on each piece, moving progressively closer to a base case.
3. **Return Bubbling (Aggregation):** When a recursive call returns its value, the parent call must decide what to do with it—whether to concatenate it into a running list, sum it into a numeric total, or construct a new modified dictionary.

In Python, every function call creates a new stack frame storing local variables and the execution pointer. When a function calls itself, Python suspends the caller's frame, pushes a new frame onto the call stack, and executes the child function. Only when the child hits its base case and returns does Python pop that frame and resume execution in the caller.

## Worked Example: Extracting Keys from Arbitrarily Nested JSON

Suppose you receive an API payload representing an organization or service graph where metadata dictionaries contain nested lists and child dictionaries. You need to extract every value associated with the key `"role"`, regardless of how deeply nested it is.

Here is the recursive implementation:

```python
def find_keys(data, target_key):
    """Recursively search data (dict, list, or primitive) and collect all values for target_key."""
    matches = []

    if isinstance(data, dict):
        for key, value in data.items():
            if key == target_key:
                matches.append(value)
            # Recurse into the value in case it contains further dicts or lists
            matches.extend(find_keys(value, target_key))
    elif isinstance(data, list):
        for item in data:
            matches.extend(find_keys(item, target_key))

    # Base case: if data is a primitive (int, str, bool, None), neither branch executes
    # and the function returns the empty matches list.
    return matches
```

Let's walk through how Python evaluates this payload:

```python
payload = {
    "organization": "Engineering",
    "lead": {"name": "Morgan", "role": "VP"},
    "teams": [
        {
            "name": "Backend",
            "members": [
                {"name": "Avery", "role": "Staff Engineer"},
                {"name": "Riley", "role": "Senior Engineer"}
            ]
        }
    ]
}

roles = find_keys(payload, "role")
print(roles)
# Output: ['VP', 'Staff Engineer', 'Senior Engineer']
```

Tracing the call stack reveals the execution flow:

- Frame 1 receives `payload` (a `dict`). It checks keys: `"organization"` (string, recurses and returns `[]`), `"lead"` (`dict`, matches `"role": "VP"` and appends `'VP'`), and `"teams"` (a `list`).
- Frame 2 receives the `"teams"` list. It iterates over the list elements, invoking Frame 3 on the first team dict.
- Frame 3 checks `"name"` and recurses into `"members"` (a `list`), which launches Frame 4.
- Frame 4 iterates over the member dicts, extracting `"Staff Engineer"` and `"Senior Engineer"` into their respective local `matches` lists.
- Each child frame returns its list to its parent, which uses `.extend()` to bubble the results up the stack into Frame 1's final return value.

## Practical Exercise: Masking Sensitive Fields in Nested Structures

Now apply this pattern to a transformation task rather than a search task.

When serializing configuration logs, you must mask sensitive values such as passwords, API keys, and session tokens before writing to disk. Because the payload contains arbitrary combinations of nested dictionaries and lists, flat filtering cannot reach keys buried inside nested objects.

### The Assignment

Write a function named `mask_sensitive_keys(data, sensitive_keys)` that takes a nested structure (`dict`, `list`, or primitive) and a set of strings representing target keys to mask.

Your function must satisfy these criteria:

- Return a **new** data structure without mutating the original input.
- For any dictionary key present in `sensitive_keys`, replace its value with the literal string `"[REDACTED]"`.
- For any dictionary key NOT in `sensitive_keys`, recursively mask its value in case it contains further nested structures.
- For any `list`, return a new list containing recursively masked elements.
- For primitive values (`int`, `str`, `float`, `bool`, `None`), return the value unchanged as the base case.

### Test Setup

Test your implementation against this sample payload:

```python
audit_payload = {
    "account_id": "act-9921",
    "auth": {
        "username": "sysadmin",
        "password": "unencrypted_secret_123",
        "tokens": [
            {"type": "bearer", "token": "jwt-token-alpha", "expires_in": 3600},
            {"type": "refresh", "token": "jwt-token-beta", "expires_in": 86400}
        ]
    },
    "preferences": {
        "theme": "dark",
        "notifications": {"email": True, "sms": False}
    }
}

sensitive = {"password", "token"}
# masked_payload = mask_sensitive_keys(audit_payload, sensitive)
```

### Self-Assessment Checklist

Before inspecting the reference implementation below, verify your function against these checks:

1. `masked_payload["auth"]["password"]` is equal to `"[REDACTED]"`.
2. `masked_payload["auth"]["tokens"][0]["token"]` is equal to `"[REDACTED]"`.
3. `masked_payload["auth"]["tokens"][0]["expires_in"]` remains `3600`.
4. `masked_payload["preferences"]["notifications"]["email"]` remains `True`.
5. The original `audit_payload["auth"]["password"]` remains `"unencrypted_secret_123"` (no in-place mutation).

### Reference Solution and Walkthrough

Here is the complete reference implementation:

```python
def mask_sensitive_keys(data, sensitive_keys):
    """Recursively returns a sanitized copy of data with sensitive_keys masked."""
    if isinstance(data, dict):
        sanitized_dict = {}
        for key, value in data.items():
            if key in sensitive_keys:
                sanitized_dict[key] = "[REDACTED]"
            else:
                sanitized_dict[key] = mask_sensitive_keys(value, sensitive_keys)
        return sanitized_dict
    elif isinstance(data, list):
        return [mask_sensitive_keys(item, sensitive_keys) for item in data]
    else:
        # Base case: primitive value (int, str, bool, float, None)
        return data
```

Notice how dictionary comprehension or a loop constructs a fresh `sanitized_dict` at each level, ensuring parent containers do not share object references with the original input. For lists, a list comprehension recursively delegates each element. When Python encounters a primitive (the base case), it returns it as-is, which becomes the value stored in the parent dictionary or list.

## Python Call Stack Limits and When to Choose Iterative Traversal

While recursion offers clear, declarative logic for hierarchical structures, CPython introduces specific architectural constraints you must account for in production.

First, Python enforces a maximum recursion depth to guard against C-level stack overflow. You can inspect this limit using `sys.getrecursionlimit()`, which defaults to 1000 frames. If a tree structure contains unbalanced nesting deeper than the configured limit, Python raises `RecursionError: maximum recursion depth exceeded`. While `sys.setrecursionlimit()` allows increasing this threshold, doing so risks crashing the interpreter process if the OS thread stack runs out of memory.

Second, Python does not perform Tail Call Optimization (TCO). In languages supporting TCO, a recursive call that occurs as the final expression of a function can reuse the existing stack frame, preventing memory growth. In Python, every recursive call allocates a new frame regardless of where the call appears in the function body.

When your data structure guarantees moderate nesting depth (such as standard JSON payloads and directory trees), recursion is idiomatic, clean, and maintainable. However, if you are parsing user-supplied input with potentially adversarial nesting depth, or processing deep linked lists, convert the algorithm to an explicit iterative loop using a Python `list` as a heap-allocated stack (`stack.append()` and `stack.pop()`). This shifts memory consumption from the call stack to the heap, bounded only by available system RAM.
