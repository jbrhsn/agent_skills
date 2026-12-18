# Handoff payload schema

The JSON that `scripts/handoff_write.py` takes via `--input` (or on stdin).

```json
{
  "snapshot": "Invoice parser service. Entry: app/main.py. Roadmap: docs/plan.md. Test: uv run pytest -q.",
  "learnings": ["Select vendor strategy by issuer VAT number; filenames are unreliable."],
  "last_session": ["2026-09-18: Added OCR fallback in app/ocr.py; scanned fixture passes. Retry configuration still open."],
  "previous_session": ["2026-09-17: Added vendor A strategy and fixture; parser tests passed."],
  "current_session": {
    "date": "2026-09-19",
    "focus": "Vendor B parsing",
    "done": ["Added VendorBStrategy in app/vendors.py and a scanned invoice fixture."],
    "decisions": ["Reuse the OCR fallback for scanned vendor B invoices."],
    "verification": ["uv run pytest -q tests/test_vendors.py: 8 passed; full suite not run."],
    "open_items": [{"text": "Move the 3s retry backoff into configuration; next edit app/config.py.", "done": false}]
  }
}
```

| Field | Required | If omitted |
|---|---|---|
| `current_session` | Yes. Replaces the whole current record. | `date` defaults to today |
| `snapshot` | No | The existing snapshot is kept |
| `learnings` | No. When supplied, it replaces the whole list. | The existing list is kept (with a warning) |
| `last_session`, `previous_session` | No. Use them to write compact summaries in place of the full records. | Rotation moves the existing records down |

**Rotation.** By default, Current moves into Last and Last moves into Previous. With `--checkpoint`, history stays in place and only Current is replaced. The helper does not merge changes into Current, so always send the full record.

**Behaviour.** The helper archives the whole outgoing file to `.agent_docs/archive/session-<timestamp>.md` before replacing it, and aborts if archiving fails. Custom sections are preserved. Older four-section handoffs are accepted. `--dry-run` prints the result and writes nothing.

**Exit codes.** 0 means success, 1 means invalid input (the message names the bad field), and 2 means a filesystem error.
