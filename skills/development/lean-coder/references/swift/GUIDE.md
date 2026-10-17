# Swift and iOS

Inspect the deployment target, Swift version, existing SwiftUI/UIKit architecture, persistence, and dependencies. Use platform capabilities where they fit without forcing a framework migration.

## State and lifecycle

### Worked corrections

| Trigger | Incorrect approach | Correction criteria | Discriminating check |
|---|---|---|---|
| Actor-owned account changes across `await` | Apply the result because execution is actor-isolated | Capture operation identity and revalidate after suspension; actor isolation alone does not settle logical freshness | Suspend A, switch to B, resume A; assert B's state is not replaced |
| Navigation cancels a load | Catch every error as network failure and retry | Preserve cancellation semantics and tie work/cleanup to its intended lifetime | Cancel at a controlled suspension; no spurious retry/error presentation and subscriptions are released |
| Storage/background behavior changes | Treat a warm simulator run as complete evidence | Inspect supported OS/device/security settings and test the affected native boundary | Exercise required locked/background/restart scenarios on suitable targets; disclose unavailable device evidence |

Choose a clear state owner and appropriate actor isolation for mutable state. Keep UI updates on the required actor and expensive work off the main thread. Match observation APIs to supported OS versions; avoid introducing availability failures.

Tie tasks to intended lifetimes and prevent stale responses from overwriting newer state. Cancellation is cooperative: propagate it and check it during long work. Account for navigation, backgrounding, termination, restoration, and offline retry; a view task is not a durable background job.

Treat each `await` as a point where actor-owned state may change before the task resumes. Capture operation identity and revalidate relevant state before applying a result; actor isolation prevents data races but does not make a multi-await workflow atomic. See [Apple's actor reentrancy guidance](https://developer.apple.com/videos/play/wwdc2021/10133/). Unstructured or detached tasks need explicit lifetime, cancellation, and error ownership.

Validate HTTP status and response shape before treating decoded data as success. Distinguish network, server, decoding, and cancellation outcomes. Test persistence migrations and recovery from interrupted writes.

For affected escaping closures, delegate references, observers, and subscriptions, check retain cycles and cleanup. Use weak captures when ownership requires them, not as a blanket rule that can drop required work. Do not map cancellation to a user-visible network error or automatically retry cancelled work.

## Platform and security

Use Keychain for appropriate secrets with accessibility settings matched to required background access. Consider file protection, backups, logout cleanup, and locked-device behavior. Bundled configuration cannot hold server secrets.

Validate deep/universal links and authorization before sensitive actions. Local biometric success gates local access; backend actions still require server authorization. Use normal TLS/ATS protections; pinning requires a threat model and rotation/recovery plan rather than being a default.

Support Dynamic Type, VoiceOver, focus, safe areas, permission denial/revocation, and meaningful offline/error states. Verify current platform/store requirements when release work touches them.

## Verification

Test business/state logic and network/persistence boundaries, plus selected UI tests for navigation, accessibility, and lifecycle. Use appropriate XCTest or Swift Testing conventions already present. Exercise supported OS/device configurations and release builds when affected; simulator evidence does not cover every hardware, performance, or background-execution property.

See [Apple's Task documentation](https://developer.apple.com/documentation/swift/task/) for cancellation and structured concurrency details.
