# Shell automation

Save newly authored shell automation under the target project's `.temp/` and execute the saved file with the matching interpreter: `bash PROJECT/.temp/task.sh` for Bash syntax or `sh PROJECT/.temp/task.sh` for POSIX shell. Do not submit generated shell programs with heredocs, `bash -c`, `sh -c`, or an assembled command string. Reuse existing project scripts first and promote maintained tooling into the target project's `scripts/` directory.

Begin a Bash script with `#!/usr/bin/env bash` and use `set -euo pipefail` when its failure behavior suits the workflow. `set -e` has exceptions, so explicitly check expected failures and cleanup boundaries. Use `bash -n` before execution and ShellCheck when it is available and relevant. For POSIX shell, avoid Bash-only syntax and validate with `sh -n`.

Quote paths and variables, pass data as arguments or files, and keep the working directory explicit. Avoid `eval`, unvalidated glob expansion, and interpolating untrusted values into commands. Use an existing project environment or tool wrapper for subprocesses; Python commands use the target `.venv` through `uv run`, while Node commands use the project's package-manager scripts or local binaries.

Use argument arrays in Bash when assembling a command; quoted strings containing multiple arguments are not equivalent. Do not parse `ls` or split filename lists on whitespace: use supported NUL-delimited traversal for arbitrary paths. Use `--` where the command supports it to keep leading-dash filenames from becoming options. Confirm required utility features on the target platform rather than assuming GNU tools on macOS or a minimal container.

Create temporary files with the platform's supported secure mechanism and clean up only paths the script created. Install cleanup traps when needed, preserve the original failure status, and account for interruption or partial writes. For generated output that must replace an existing file coherently, stage and validate it before a supported same-filesystem rename; cross-filesystem moves and durable recovery have different guarantees.

For changes to automation, exercise nonzero subprocess status, interrupted or partial work, reruns, and paths with spaces or leading dashes when relevant. A pipeline's last command succeeding does not establish that earlier commands succeeded; inspect the matching shell's pipeline semantics and expected failures.

## Worked corrections

| Trigger | Incorrect approach | Correction criteria | Discriminating check |
|---|---|---|---|
| A filename contains spaces or starts with a dash | Expand a command string or unquoted filename | In Bash, use an argument array and quoted expansion; add `--` only where the utility supports it | Run against isolated files named `two words.txt` and `-option.txt`; assert exact intended files are processed |
| Producer fails but a later pipeline stage succeeds | Trust only the final command's exit | Use the selected shell's supported pipeline-status mechanism and explicitly handle expected failures | Force the producer to fail; assert nonzero overall result and no published partial output |
| Replacement output may fail midway | Redirect directly over the destination | Stage, validate, and replace under the applicable filesystem contract; clean only owned temporary paths | Interrupt before replacement and assert prior valid output remains; check failure status survives cleanup |
