# React Native

Use [TypeScript / React](../typescript-react/GUIDE.md) for shared language/state guidance and [Swift](../swift/GUIDE.md) or [Kotlin](../kotlin/GUIDE.md) when modifying native code. Check the repository's React Native/Expo versions, native architecture, navigation, and supported OS targets before choosing APIs.

## Boundaries and lifecycle

### Worked corrections

| Trigger | Incorrect approach | Correction criteria | Discriminating check |
|---|---|---|---|
| Native event callback survives remount/account change | Add a listener on every mount without ownership | Remove owned listeners and validate current operation/account before applying callbacks | Mount/unmount/remount, deliver stale and current callbacks; assert one current effect and cleanup |
| New native dependency is added | Ship only a JavaScript over-the-air update by assumption | Check installed runtime/native capabilities and release policy; select the required native build when incompatible | Exercise the actual supported build/runtime matrix; a Jest module mock cannot establish linking compatibility |
| Secret-storage behavior changes | Mock storage and call protection verified | Inspect native-backed storage, backup/logout semantics and supported targets | Native boundary checks for persistence, cleanup and access conditions; report missing device evidence |

Reuse the established native and JavaScript libraries where suitable. Cross-platform code does not imply identical behavior: specify platform differences in permissions, background execution, navigation/back handling, links, keyboards, safe areas, and storage.

Handle app suspension, termination, offline state, reconnection, and account changes. Separate pending optimistic state from server-confirmed state. Durable background work requires a supported platform mechanism, not an assumed long-lived JS timer.

Give native event listeners and subscriptions an owner and remove them on cleanup; account for remounts, development reloads, and duplicate callbacks. Before applying an async native result, check that its screen/account/operation identity is still current. Validate bridge payloads at the receiving boundary rather than trusting TypeScript declarations to describe native runtime data.

Virtualize genuinely large lists, use stable item identity, and measure JS/UI thread work, memory, startup, image cost, and bridge/native calls. Do not move arbitrary heavy computation into animation worklets; it may block UI work. Choose workers/native processing or batching based on measured workload and runtime support.

## Security and compatibility

Use maintained Keychain/Keystore-backed storage for appropriate secrets, with explicit backup and logout behavior. AsyncStorage and bundled environment values are not secret stores. Validate deep links, WebView navigation/messages, and server authorization independently of UI state.

Check native dependency compatibility, autolinking/build configuration, and release behavior. Over-the-air updates must match installed native capabilities and the project's release policy; a JS-only change can still require a new native binary.

For Expo projects, determine whether the feature works in the project's current runtime or needs a [development/native build](https://docs.expo.dev/workflow/customizing/) before choosing a dependency. Preserve the existing managed/prebuild/bare workflow. Do not assume changing JavaScript dependencies, plugins, or native configuration can be delivered solely by an over-the-air update; check [runtime-version compatibility](https://docs.expo.dev/eas-update/runtime-versions/).

## Verification

Test hooks/components with the project's supported tooling through observable user behavior. Add native integration or device end-to-end tests where permission, link, storage, navigation, or lifecycle behavior crosses the boundary. Test both supported platforms, accessibility, denied permissions, and release builds when affected. Do not present one simulator's debug performance as a production benchmark.

For performance claims, measure in the release configuration on representative devices, distinguishing JS-thread and native UI-thread costs. Use [React Native's performance guidance](https://reactnative.dev/docs/performance) for the installed version. A Jest mock of a native module can verify JS orchestration but cannot establish permissions, linking, storage protection, or native-build compatibility.
