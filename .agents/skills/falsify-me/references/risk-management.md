# Risk Management Grounded in ICH Q9(R1)

## Sources and Scope

- Japanese baseline reference: [Quality Risk Management Guideline (with correction notice, Japanese)](https://www.pmda.go.jp/files/000265168.pdf) — notified 2023-08-31, includes 2023-10-04 correction.
- English comparison reference: [ICH Q9(R1), Quality Risk Management](https://www.pmda.go.jp/files/000273165.pdf) — adopted 2023-01-18; posted history includes 2025-01-15 errata correction.

This document is an applied summary and operational design for this skill, not an official translation or full guideline text. Copyright in the source guideline belongs to ICH; ICH has neither reviewed nor endorsed this skill. Check source terms and third-party rights before any reproduction or re-adaptation.

Treat the Japanese PMDA text as the baseline reference and the English text as the comparison reference. When a suspected difference between language versions could alter a judgment, record both versions, sections, and wording differences rather than resolving ambiguity by unsupported inference. In pharmaceutical quality contexts, prioritize scientific knowledge and patient protection (and note product availability/supply risk where relevant), while preserving applicable regulations, internal SOPs, and expert/owner judgment. Using Q9(R1) for general discourse, projects, or software is an adaptation defined by affected stakeholders and goals, not a claim that Q9 directly regulates those domains.

## Q9(R1) Section Mapping (Section Headings Checked on 2026-12-07)

| Q9(R1) Section | Core Guideline Principle | How This Skill Operationalizes It |
| --- | --- | --- |
| 3 | Scientific knowledge, patient protection, commensurate effort and documentation | Link findings to evidence and harm; avoid ritual formality |
| 4.1–4.2 | Responsibilities and initiating QRM (defining the risk question) | State the risk question, scope, missing info, and decision authority |
| 4.3 | Risk assessment (identification, analysis, evaluation) | Separate failure mode, conditions, harm, likelihood, severity, evidence, uncertainty |
| 4.4 | Risk control (reduction and acceptance) | Pair proposed controls with effectiveness checks, secondary risks, and residual risk |
| 4.5–4.6 | Risk communication and review | Name recipients and concrete triggers for re-evaluation |
| 5.1 | Formality in QRM | Scale depth qualitatively by uncertainty, importance, and complexity |
| 5.2 | Risk-based decision-making | Ground decisions in science/data and separate verdicts from risk acceptance |
| 5.3 | Managing and minimizing subjectivity | Enforce existing anti-bias mechanisms and explicit qualitative bases |

Note: Only the ICH/PMDA section headings were cross-checked on 2026-12-07; clause-by-clause PDF verification has not been run. Mentions of product supply/availability risk in pharmaceutical quality are contextual notes and are not attributed to a specific section number here.

## Qualitative Formality Guide (§5.1)

Q9(R1) treats formality as a continuum shaped by **uncertainty**, **importance**, and **complexity**, not a rigid binary or numeric scoring grid. The three levels below are a **local qualitative guide** designed for this skill (not a mechanical threshold table or Q9-mandated scale). Never cite limited time or resources to justify unnecessarily low formality, and never omit material unresolved issues just to stay brief.

- **Low**: Minor impact, well-understood scope, low complexity, and reversible consequences. Keep the risk note to a few sentences; **do not emit formal risk tables**.
- **Moderate**: Material decision impact, partial uncertainty, cross-component dependencies, or moderate reversibility cost. Walk the 3-block checklist internally and report material risk items clearly.
- **High**: Pharmaceutical quality/patient safety, irreversible commitment, regulatory/compliance exposure, high complexity, or disputed/missing acceptance criteria for consequential decisions (missing acceptance criteria alone in low-impact topics is recorded as *unresolved* without escalating formality to High). Apply the full 3-block checklist and the 3-layer Moderate/High output skeleton.

## 3-Block Evaluation Checklist

**For Moderate or High formality, check exhaustively; report only material items. For Low formality, skip this checklist and keep risk remarks to a few sentences.**

### Block A — Scope & Risk Assessment (§4.1–4.3)
- [ ] **Risk Question & Authority (§4.1–4.2)**: Is the specific risk question stated, along with scope, relied-upon assumptions, and the responsible decision maker?
- [ ] **Hazard / Failure Mode & Conditions**: What fails, and under what concrete trigger or boundary conditions?
- [ ] **Harm & Affected Parties**: Who or what goal is harmed, and how severely? (For pharmaceutical quality, prioritize patient protection and note product supply/availability impact where applicable.)
- [ ] **Qualitative Likelihood & Severity**: What is the qualitative basis for likelihood and severity? Treat unknown likelihood as unknown, never as low risk. Never invent probabilities, numeric scores, RPNs, or acceptance thresholds; use detectability only when appropriate to the selected method.
- [ ] **Existing Controls**: What controls already exist, and do they actually hold under the stated failure condition?
- [ ] **Evidence & Uncertainty**: Are supporting points labeled `Observed`, `Derived`, or `Hypothesis`, with key gaps named?

### Block B — Risk Control & Risk-Based Decision-Making (§4.4, §5.2)
- [ ] **Minimum Control & Effectiveness Verification**: What minimal control mitigates the failure, and how will its effectiveness be verified? Label unimplemented controls as *proposed*.
- [ ] **Newly Introduced / Secondary Risks**: Does the proposed control create a new failure path, operational burden, or blind spot?
- [ ] **Estimated Residual Risk**: What risk remains after the control? Label predicted outcomes prior to verification as *estimated*.
- [ ] **Acceptance Basis & Decision Authority (§5.2)**: Are decisions grounded in scientific knowledge, data, and stated acceptance criteria? Separate documented acceptance and its decision maker from your recommendation. Never equate `SURVIVES` with acceptable risk or make unassigned acceptance decisions; mark missing criteria or decisions as *unresolved*.

### Block C — Communication & Review (§4.5–4.6)
- [ ] **Communication Recipients (§4.5)**: Which owners, reviewers, operators, or affected users must receive the risk and residual-uncertainty summary?
- [ ] **Review Triggers (§4.6)**: What changes in assumptions, external dependencies, input formats, control effectiveness, or new incidents/evidence require revisiting the conclusion or acceptance decision?

## Managing Subjectivity (§5.3 — Mapping to Existing Skill Mechanisms)

Rather than adding a duplicate subjectivity checklist, apply the skill's built-in safeguards explicitly during risk evaluation:

| §5.3 Subjectivity Source | Built-in Skill Safeguard |
| --- | --- |
| Confirmation bias & anchoring | Active search for disconfirming evidence and counterexamples (Step 2) |
| Adversarial overreach / invented defects | Self-refutation against existing controls and scope (Step 3) |
| Unverified memory presented as fact | `Observed` restricted to session-inspected sources/outputs; training knowledge treated as `Hypothesis`; time-sensitive lookup rule (Step 4) |
| Echo-chamber / duplicate sources | Counting reports tracing to one origin as one source; preferring primary sources (Step 4) |
| Arbitrary risk scoring & hidden assumptions | Ban on invented probabilities/RPNs/thresholds; explicit qualitative basis and stated assumptions |

## Moderate / High Output Skeleton (3-Layer Separation)

**Use only for Moderate or High formality; for Low formality, omit these headings and formal risk tables while keeping the 3-layer distinctions in compact prose.**

1. **Layer 1 — Claim Verdicts**: Target, risk question, tested scope, exact verdict token (`SURVIVES` / `REVISE` / `FAILS` / `INCONCLUSIVE`) per material claim, and strongest evidence-tagged challenges.
2. **Layer 2 — Proposed Improvement & Actual Verification Status**: Minimum justified revision/control (labeled *proposed* if unimplemented), one-pass re-examination for secondary risks, and actual verification state (`untested`, `statically examined`, `execution-checked`, etc.).
3. **Layer 3 — Material Risk & Acceptance Status**: Material hazards/residual risks (labeled *estimated* if unverified), documented acceptance & decision maker vs. *unresolved* criteria/decisions, required communication, and review triggers.

## Local Design Distinction & Worked Example

The four falsification verdicts, `Observed`/`Derived`/`Hypothesis` evidence labels, 3-layer separation, Qualitative Formality Guide, checklists, output skeleton, and worked example below are local designs of this skill, not Q9-prescribed formats. FMEA is optional, and detectability need not be forced as an independent factor in every method.

**Example**: In a proposal to replace manual double-entry (aimed at preventing transcription errors) with automated batch ingestion, batch ingestion can propagate a single schema or mapping error across all records simultaneously. When frequency data for mapping errors are absent, report likelihood as *unknown* (not low) and propose reconciliation checks and exception-detection tests. Before those tests run, state residual risk as *estimated* and risk acceptance as *unresolved* pending the designated decision maker, rather than declaring acceptance via an invented score. Define input-format changes, pipeline updates, or new discrepancy incidents as review triggers.
