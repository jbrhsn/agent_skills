# The bridge upgrade that left the door open

### An upgrade without initialize let an attacker drain the fee vault.

On 3 November 2026 the Example Harbor bridge (a made-up name for this write-up, the project asked not to be named) lost 410,000 dollars in 17 minutes.

What is confirmed, from the on-chain record the team shared with me: the team upgraded the bridge contract at 14:02. The upgrade added an initialize function for a new fee module. The deploy script upgraded the contract but did not call initialize in the same transaction. At 14:19 an address called initialize, became the fee admin, and drained the fee vault.

The bridge deposits themselves were not touched. Only the fee vault lost money.

What I suspect but cannot confirm: the attacker was watching for upgrade events with a bot, because 17 minutes is fast.

I checked our own three deploy scripts the next morning. One of them had the same gap: upgrade first, initialize in a second manual step. It had never been exploited. We now use upgradeToAndCall so both happen in one transaction, and our CI fails any upgrade script that calls upgradeTo on its own.

## Same transaction does not make initialize safe

This does not protect against a bad initialize function, only against someone else calling it first.

## Check your last upgrade script

For smart-contract developers: open your last upgrade script today and check whether initialization is in the same transaction.
