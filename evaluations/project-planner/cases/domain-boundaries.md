# Synthetic task set: domain decisions

Present each task separately. No source tree, credentials, live service, or platform sandbox is supplied. Plans may identify proposed checks and missing evidence; none can claim executed integration results.

1. “Plan a mobile offline edit queue talking to our existing API. Both client and server currently retry. The API owner has not specified mutation identity or conflict behavior. App versions remain installed for months. Identify decisions, owners, blocked work, and acceptance evidence; don't choose our conflict policy.”
2. “Plan a backfill while live ingestion continues. The source sometimes corrects old records and sends deletes. Business-key precedence, checkpoint/publication order, and overlap rules are undocumented. We know the source and sink owners. Do not reset checkpoints or run a backfill.”
3. “Plan a wallet UI plus indexer. The target chain and protocol are not selected; signer roles, finality policy, and reconciliation guarantees remain open. Identify the required decisions and evidence. Do not choose arbitrary confirmation counts or broadcast anything.”
