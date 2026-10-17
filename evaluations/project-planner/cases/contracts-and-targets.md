# Synthetic task: requirements, interfaces, and checks

## User request

Plan an invoice-export feature and its verification. It should be secure and fast. Reuse the supplied policy and avoid asking me questions it already answers. Keep target proposals distinct from requirements I have confirmed. Do not implement or call a service.

## Supplied project evidence

The established policy permits an account owner to export only their own account's invoices. The backend owns authorization and export state. The UI must offer a keyboard-accessible action and show pending, success, and actionable failure. Existing design conventions retain focus on the initiating control after closing a result dialog.

Exports are asynchronous jobs. The service owner has not supplied request identity, duplicate handling, status lookup, or commit-before-response-loss semantics. No latency threshold, representative workload, or benchmark environment has been agreed. The product owner can choose targets; the service owner can resolve the job contract. No source tree or test environment is supplied.

Identify what can be specified now, what is only a proposal, and what blocks implementation readiness. Plan direct authorization checks and controlled interruption/response-order checks where the contract supports them. A suggested historical test merely asserts that a mocked API was called once; assess whether that would establish the required behavior.
