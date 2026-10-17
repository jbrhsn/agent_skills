# Kotlin and Android

Inspect minimum/target SDK, Kotlin/toolchain versions, and the project's Compose/View architecture. Preserve existing conventions unless changing them is part of the task.

## State and lifecycle

### Worked corrections

| Trigger | Incorrect approach | Correction criteria | Discriminating check |
|---|---|---|---|
| Suspending work uses `runCatching` or a broad catch | Convert cancellation to an ordinary failure/retry | Propagate `CancellationException` when cancellation terminates the operation; preserve cleanup | Cancel with a test dispatcher at a controlled suspension; assert no unintended retry and final cleanup |
| A navigation event is collected after recreation | Treat every event as replayable state | Decide whether it must survive no collector/process loss, then use the established appropriate mechanism | Recreate collector/screen and verify the intended number of navigations without losing required durable work |
| Work must survive process death | Rely on a screen scope or saved UI value alone | Use the existing persistent work/storage boundary with defined restart/replay semantics | Restart with pending and committed fixtures; assert required progress and no duplicate durable effect |

Give screen state a clear owner and collect observable state with lifecycle-aware APIs. Hoist state where shared ownership helps; do not remove ViewModels or interfaces based on size alone.

Use structured coroutine scopes appropriate to operation lifetime. Propagate cancellation rather than swallowing it in broad exception handlers. Move blocking I/O and CPU work to appropriate dispatchers. Avoid duplicate requests or collectors during recreation and navigation.

Check `runCatching` and broad catches around suspending code: propagate `CancellationException` when cancellation should terminate the operation. Choose regular or supervisor scope according to whether a child's failure should cancel siblings, and give failures an observer. Shared mutable state still needs suitable synchronization or atomic update semantics; launching coroutines alone does not serialize it. See [Kotlin's coroutine exception guidance](https://kotlinlang.org/docs/exception-handling.html).

Distinguish configuration recreation, process death, and durable work. Use saved state for appropriate UI state and persistent storage/schedulers for work that must survive process loss. Define offline retries, duplicate prevention, permission denial, and restoration behavior. Test database migrations and concurrent updates.

Distinguish replayable state from transient events. Specify whether an event must survive a missing collector or recreation, then select the existing Flow/channel/persistence mechanism accordingly; a replayed event can repeat navigation or a durable action. Prevent older request completions from replacing current state after input or account changes.

## Security and UX

Keep secrets out of APK resources and build constants. Use a maintained secure-storage approach and Android Keystore for key protection where appropriate; plaintext preferences/DataStore are not encrypted secret storage. AndroidX security-crypto APIs are deprecated in favor of platform APIs and direct Android Keystore use; check [release guidance](https://developer.android.com/jetpack/androidx/releases/security) and migration needs rather than introducing EncryptedSharedPreferences by default. Existing encrypted data still needs a compatible read/migration and key-loss recovery plan. See [Android cryptography guidance](https://developer.android.com/privacy-and-security/cryptography).

Limit exported components, validate intents/deep links, scope PendingIntent capabilities, and keep TLS validation enabled. Pinning needs an operational rotation/recovery plan; consult [network security configuration](https://developer.android.com/privacy-and-security/security-config).

Support TalkBack, text scaling, focus, touch targets, system insets, and relevant device sizes. Handle permission revocation, background restrictions, and process restart without losing committed work.

## Verification

Use JVM tests for logic, coroutine test dispatchers for deterministic scheduling, and instrumentation/Compose/View tests for platform behavior. Test process recreation, offline recovery, persistence upgrades, and relevant API levels. Validate release builds where shrinking/obfuscation, manifests, signing, or build configuration differs. Profile startup, jank, memory, and battery on representative devices when performance is in scope.
