# Code: From Behavioral Contract to Counterexample and Minimum Fix

## 1. Behavioral Contract to Lock

- Lock expected inputs, outputs, state transitions, side effects, exception handling, and backward-compatibility guarantees.
- Ask for clarification only when an unspecified contract detail would change the verdict; otherwise disclose interpretive assumptions.

## 2. Mode-Specific Challenge Axes

Select the axes relevant to the target code:

- **Input Boundaries**: Empty inputs, nulls, zero/negative values, extremes, malformed encodings, or type mismatches.
- **State & Invariants**: Broken state transitions, stale caches, partial-update failures, or violated invariants.
- **Concurrency & Ordering**: Race conditions, reentrancy, lock/transaction ordering, or non-idempotent retries.
- **External Dependencies & Errors**: Timeouts, partial failures, swallowed exceptions, or unguarded resource leaks.
- **Compatibility & Side Effects**: Unintended mutations, breaking API/schema shifts, or silent behavioral regressions.

## 3. Evidence and Minimum Fix Rules

- Cite exact files and lines, minimal reproducing input, expected result, and actual or derived result.
- Confirm existing guards, caller guarantees, and contract scope; withdraw objections defeated by existing code.
- Maintain strict evidence boundaries: inspected code text and executed runtime outputs are **Observed**; unexecuted behavioral conclusions inferred from reading code are **Derived**; issues requiring unverified external assumptions are **Hypothesis**. Never mix static derivation with executed reproduction.
- Propose the smallest compatibility-preserving diff when a fix is warranted, and re-examine it once for newly introduced side effects and needed regression tests. For non-trivial changes, note concrete test conditions or observations that could disprove the fix before adoption, distinguishing checked scope from unchecked scope.
- Respect authorized edit/execution boundaries; never report an unexecuted fix as verified or passing.

## 4. Q9(R1) Escalation Triggers

- Read [risk management](risk-management.md) when defects affect user safety, data integrity, security, critical business workflows, or pharmaceutical quality.
- In pharmaceutical quality contexts, explicitly address patient protection, relevant SOPs, and the designated decision authority.

## 5. Output Focus & Example

Prioritize: behavioral contract, material issues with evidence labels, minimal counterexample, minimal fix (if warranted), regression checks, and actual verification status.

**Example**: Under a contract requiring `ValueError` on empty input, `sum(xs) / len(xs)` alone raises `ZeroDivisionError` on `[]` — a `Derived` defect from reading the code. Propose an empty-input guard and verify with empty, single-element, and normal inputs; if a guard is already present upstream or inline, withdraw the empty-input objection.
