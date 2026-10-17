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

## Lists, entry points, and user controls

Use the installed React Native/navigation/permission APIs and matching documentation. These decisions extend existing state ownership; they do not mandate a new router, list library or permission package.

| Trigger | Implementation decision | Discriminating check |
|---|---|---|
| Virtualized rows contain persistent selection/drafts/progress | Store state that must survive scrolling outside the row under a stable item ID. Pass changed render dependencies through immutable props, using `extraData` when needed for FlatList's shallow comparison. Use `getItemLayout` only with known geometry, including separators; larger text may invalidate fixed heights. See [FlatList contracts](https://reactnative.dev/docs/flatlist). | Select/edit, scroll outside the render window, return, then reorder/insert items: state follows the same ID and visible content updates without another unrelated render. |
| Deep links enter cold or running apps | Inspect the existing router first; it may already own both initial URLs and subsequent events. Validate route/parameters and protect sensitive data regardless of entry path. Distinguish a `canOpenURL` configuration failure from an absent destination app. See [Linking](https://reactnative.dev/docs/linking). | Open the same valid route from cold launch and a running app, plus unsupported and signed-out protected routes. Adding a second listener must not duplicate effects. |
| Native action requires runtime permission | Branch using the platform/library's actual statuses. Android's granted/denied/never-ask-again outcomes do not define every iOS/library contract. For denial requiring Settings, provide appropriate recovery instead of repeatedly prompting; recheck before invoking the protected operation after return. See [PermissionsAndroid](https://reactnative.dev/docs/permissionsandroid). | Denial never invokes the action; Settings return enables it only after permission is granted; unrelated features remain usable. |
| Custom control changes busy/disabled/checked/selected state | Expose an accessible name, role, value and applicable state using supported APIs; keep announced state consistent with actual behavior. See [accessibility controls](https://reactnative.dev/docs/accessibility). | Repeated activation of a busy submit control cannot duplicate submission. Check state in component tests, then focus and announcements with VoiceOver/TalkBack; a queryable label alone is insufficient native evidence. |

**Worked list repair:** A selected checkbox disappears after a row leaves the window. Stable keys alone do not retain discarded row-local state. Move selection to the existing list/store owner keyed by item identity and pass the changed dependency to the list; verify scroll-away/return and insertion before that item. Tune rendering windows only for measured rendering costs, not to hide lost state.

## Security and compatibility

Use maintained Keychain/Keystore-backed storage for appropriate secrets, with explicit backup and logout behavior. AsyncStorage and bundled environment values are not secret stores. Validate deep links, WebView navigation/messages, and server authorization independently of UI state.

Check native dependency compatibility, autolinking/build configuration, and release behavior. Over-the-air updates must match installed native capabilities and the project's release policy; a JS-only change can still require a new native binary.

For Expo projects, determine whether the feature works in the project's current runtime or needs a [development/native build](https://docs.expo.dev/workflow/customizing/) before choosing a dependency. Preserve the existing managed/prebuild/bare workflow. Do not assume changing JavaScript dependencies, plugins, or native configuration can be delivered solely by an over-the-air update; check [runtime-version compatibility](https://docs.expo.dev/eas-update/runtime-versions/).

When Expo SecureStore uses biometric protection, define recovery for missing or invalidated credentials, including enrollment changes. Do not classify every read error or canceled authentication prompt as permanent key loss, and do not make local secure storage the sole copy of irreplaceable data. Verify the installed SDK's result semantics, logout cleanup and Android backup exclusions; do not assume uninstall clears iOS credentials or reinstall restores them. Test the applicable biometric-change/reinstall recovery on suitable targets and record unavailable evidence. See [SecureStore lifecycle and backup limits](https://docs.expo.dev/versions/latest/sdk/securestore/).

## Verification

Test hooks/components with the project's supported tooling through observable user behavior. Add native integration or device end-to-end tests where permission, link, storage, navigation, or lifecycle behavior crosses the boundary. Test both supported platforms, accessibility, denied permissions, and release builds when affected. Do not present one simulator's debug performance as a production benchmark.

For performance claims, measure in the release configuration on representative devices, distinguishing JS-thread and native UI-thread costs. Use [React Native's performance guidance](https://reactnative.dev/docs/performance) for the installed version. A Jest mock of a native module can verify JS orchestration but cannot establish permissions, linking, storage protection, or native-build compatibility.
