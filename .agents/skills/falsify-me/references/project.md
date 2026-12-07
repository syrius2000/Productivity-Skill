# Early Project: From Failure Conditions to a Viable Plan

## 1. Viability Contract to Lock

- Lock the objective, success criteria, scope, indispensable prerequisites, external dependencies, and **reversibility** (cost and feasibility of rolling back or stopping once started).
- Use reversibility to weight judgment rigor and validation order: validate high-irreversibility dependencies before irreversible commitments.
- Even when code snippets appear, make this the primary mode whenever the core question is plan or architecture viability.

## 2. Mode-Specific Challenge Axes

- **Causal Failure Paths**: Describe concretely *what* fails, *under what condition*, and *which objective becomes unreachable* (do not stop at listing generic risks).
- **Unknowns & Unverified External Specs**: Mark unknown prerequisites as unknown; never treat unverified third-party service behavior, quotas, or SLA details as established fact.
- **Single Points of Failure & Lock-in**: Check whether an early commitment creates irreversible lock-in, silent single points of failure, or unrecoverable data/state loss.
- **Control Resilience**: Re-examine whether the original plan already survives under stated constraints or existing safeguards before retaining an objection.

## 3. Minimum Experiment and Revision Rules

- Attach a **minimum experiment**, the **observable outcome**, and explicit **continue / revise / stop decision criteria** to each critical unknown.
- Never invent numeric targets or thresholds without evidence; mark missing thresholds as undecided.
- Choose the smallest justified intervention: prerequisite verification, scope reduction, step reordering, or design change. If the core objective itself cannot reasonably be met, recommend pivoting or stopping rather than adding heavy requirements to keep a broken plan alive.

## 4. Q9(R1) Escalation Triggers

- Read [risk management](risk-management.md) when the plan involves irreversible commitments, safety/patient impact, regulatory exposure, external-dependency hazards, or uncertain risk acceptance.
- Connect material failure conditions to impacts, existing controls, estimated secondary/residual risks, decision authority, communication recipients, and review triggers. Never make risk-acceptance or go-ahead decisions on behalf of the responsible owner.

## 5. Output Focus & Example

Prioritize: objective and viability prerequisites (including reversibility), top causal failure scenarios, minimum experiments with decision criteria, minimal revised direction, and risk/acceptance state.

**Example**: A design that requires offline operation yet relies solely on an external API for core judgment cannot meet its viability condition offline (`FAILS` for the offline-capable claim). Report the original plan's `FAILS` verdict separately from the unverified status of a local-processing alternative, and propose an experiment that cuts network access and observes expected inputs and outputs.
