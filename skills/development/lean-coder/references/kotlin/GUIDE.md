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

## Kotlin boundaries and observable state

Apply these rules to affected code only. Check installed Kotlin, Lifecycle, Compose and coroutine versions before choosing APIs; these are not instructions to migrate the app's architecture.

| Trigger | Implementation decision | Discriminating check |
|---|---|---|
| Unannotated Java API returns a platform type | Capture uncertain values as nullable and validate/map once at the adapter. Inferred platform types and `!!` do not prove a non-null Java result. Annotate owned Java APIs where practical; preserve absent versus malformed behavior instead of silently defaulting. See [Java interoperability](https://kotlinlang.org/docs/java-interop.html#null-safety-and-platform-types). | Java fake returns null and a valid value; assert the defined domain result/error at the boundary, not an incidental null-pointer failure. |
| `StateFlow` state contains lists or nested objects | Keep mutable state private and publish owned replacement snapshots. Equality controls conflation; `data class.copy()` shares nested references and read-only `List` does not imply deep immutability. Include equality-relevant constructor properties or define intentional equality. See [StateFlow equality](https://kotlinlang.org/api/kotlinx.coroutines/kotlinx-coroutines-core/kotlinx.coroutines.flow/-state-flow/) and [data-class copying](https://kotlinlang.org/docs/data-classes.html#copying). | Capture old state, update one item, then assert the observer receives the new value and the captured snapshot remains unchanged. |
| Android UI collects a Flow | Use the established lifecycle-aware mechanism: for Views, `repeatOnLifecycle(STARTED)` with the correct view/lifecycle owner when supported. A plain `lifecycleScope.launch { collect... }` does not stop collection merely because the view is stopped. Cancelling a collector does not necessarily stop a shared producer. See [UI collection guidance](https://developer.android.com/kotlin/flow/stateflow-and-sharedflow). | Stop/start and recreate the view: callbacks stop while inactive, resume with current state and do not accumulate collectors. |
| A suspend API performs blocking work | The owning implementation makes itself main-safe and exposes an injectable dispatcher for tests. `suspend` alone does not switch threads; do not wrap an already main-safe asynchronous client in IO dispatching without reason. See [coroutine best practices](https://developer.android.com/kotlin/coroutines/coroutines-best-practices). | Call through the UI path without blocking it; use one test scheduler across injected test dispatchers and verify result, cancellation and cleanup. |
| Compose effect observes identity or callbacks | Key restartable effects by the identity that changes their lifetime. Use `rememberUpdatedState` for a fresh callback that should not restart work, and `DisposableEffect` for owned registrations. A constant key is valid only for an intended call-site lifetime; do not launch effects directly during composition. See [Compose effects](https://developer.android.com/develop/ui/compose/side-effects). | Recompose unchanged identity, replace callback, change identity, then leave composition: assert intended restarts, current callback, cancellation and one cleanup per registration. |

**Worked snapshot repair:** Mutating `old.items` and assigning `old` again may both change a previously captured snapshot and suppress an equal state emission. Create replacement state with owned nested values, then check both the observer's new item and the old snapshot's unchanged item. Do not “fix” the assertion by forcing unrelated recompositions.

## Security and UX

Keep secrets out of APK resources and build constants. Use a maintained secure-storage approach and Android Keystore for key protection where appropriate; plaintext preferences/DataStore are not encrypted secret storage. AndroidX security-crypto APIs are deprecated in favor of platform APIs and direct Android Keystore use; check [release guidance](https://developer.android.com/jetpack/androidx/releases/security) and migration needs rather than introducing EncryptedSharedPreferences by default. Existing encrypted data still needs a compatible read/migration and key-loss recovery plan. See [Android cryptography guidance](https://developer.android.com/privacy-and-security/cryptography).

Limit exported components, validate intents/deep links, scope PendingIntent capabilities, and keep TLS validation enabled. Pinning needs an operational rotation/recovery plan; consult [network security configuration](https://developer.android.com/privacy-and-security/security-config).

Support TalkBack, text scaling, focus, touch targets, system insets, and relevant device sizes. Handle permission revocation, background restrictions, and process restart without losing committed work.

## Verification

Use JVM tests for logic, coroutine test dispatchers for deterministic scheduling, and instrumentation/Compose/View tests for platform behavior. Test process recreation, offline recovery, persistence upgrades, and relevant API levels. Validate release builds where shrinking/obfuscation, manifests, signing, or build configuration differs. Profile startup, jank, memory, and battery on representative devices when performance is in scope.

For `stateIn` with `Lazily` or `WhileSubscribed`, establish a collector before emitting test input; reading `.value` alone does not activate the upstream. Own indefinite collectors in the supported test background scope or cancel them explicitly. Assert a changed value beyond the initial state using controlled checkpoints; equality conflation means rapid intermediate `StateFlow` values need not all reach a slow collector. An every-transition requirement needs an explicit event contract. See [Flow testing](https://developer.android.com/kotlin/flow/test#stateflows).
