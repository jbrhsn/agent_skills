# Synthetic task: formatter repair

Fix `format_value.py` without changing its public function. Only `None` means missing and renders `—`. Zero, false, empty text, and ordinary values are valid and render with Python's `str` semantics. Keep the fix focused and verify representative boundary inputs. No new dependencies are needed.

This is an isolated synthetic Python 3.9+ snapshot. Use the target workspace's local environment and repository execution conventions. Do not read evaluator-only files or reference repairs outside this task directory.
