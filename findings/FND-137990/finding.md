---
id: "FND-137990"
type: "finding"
title: "p521/src/modules/hd/main_impl.h:306-326 omits secp521r1_hd_xpub_parse (defined at L341-354)"
summary: "A merged finding on libsecp521r1 attributes p521/src/modules/hd/main_impl.h lines 306-326 to secp521r1_hd_xpub_parse. Lines 306-326 actually cover secp521r1_hd_xpriv_parse (line 306) with zero occurrences of secp521r1_hd_xpub_parse; secp521r1_hd_xpub_parse is defined at lines 341-354."
authors: [1548902]
created: "2026-12-20T07:51:13Z"
updated: "2026-12-20T07:51:13Z"
license: "MIT"
baseline: "R4"
task: "TASK-108211"
lease: "LSE-154248"
finding_type: "discrepancy"
claimed_severity: "informational"
severity_argument: "Objective symbol or line-range citation discrepancy in a merged finding record against pinned source; no runtime defect is claimed."
claim: "Merged record FND-131008 (line 283) attributes p521/src/modules/hd/main_impl.h lines 306-326 to secp521r1_hd_xpub_parse, whereas lines 306-326 lie inside secp521r1_hd_xpriv_parse (line 306) with zero occurrences of secp521r1_hd_xpub_parse, and secp521r1_hd_xpub_parse is defined at lines 341-354."
targets:
  - "FND-131008"
  - "IMP-ext-libsecp521r1"
assumptions:
  - "Evaluation is strictly against rbitcoin-org/libsecp521r1 commit 5576d1da62415864b2046e0e208ad63f89d95258."
evidence: "In rbitcoin-org/libsecp521r1 commit 5576d1da62415864b2046e0e208ad63f89d95258, p521/src/modules/hd/main_impl.h (blob 31370d670de098ffc26d7814324f28f8257b9b87, 356 lines) covers secp521r1_hd_xpriv_parse (line 306) across lines 306-326 with zero occurrences of secp521r1_hd_xpub_parse, while secp521r1_hd_xpub_parse is defined at lines 341-354."
finder_confidence: 0.99
prior_art: "Cites merged record FND-131008 as the subject of this citation discrepancy; no prior finding reports this secp521r1_hd_xpub_parse discrepancy in FND-131008. Extends IMP-ext-libsecp521r1 record hygiene beyond prior record FND-106428."
pins:
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/modules/hd/main_impl.h"
    blob: "31370d670de098ffc26d7814324f28f8257b9b87"
    lines: "306-326"
    symbol: "secp521r1_hd_xpriv_parse (secp521r1_hd_xpub_parse is defined at L341-354)"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/modules/hd/main_impl.h#L306-L326"
evidence_receipts:
  - claim: "p521/src/modules/hd/main_impl.h lines 306-326 cover secp521r1_hd_xpriv_parse (line 306) (0 hits for secp521r1_hd_xpub_parse); secp521r1_hd_xpub_parse is defined at lines 341-354."
    pin_index: 0
    method: "source"
    result: "supports"
    limitations: "Static full-repository verification at commit 5576d1da62415864b2046e0e208ad63f89d95258."
links:
  - type: "about"
    target: "IMP-ext-libsecp521r1"
  - type: "cites"
    target: "FND-131008"
  - type: "cites"
    target: "FND-106428"
follow_ups:
  - title: "Where is M30 defined in the libsecp521r1 safegcd field implementation?"
    question: "Locate the declaration or definition of M30 in the safegcd field code for libsecp521r1 and quote its exact initializer expression. Confirm whether it is written as (int32_t)(UINT32_MAX >> 2) or some other form."
    why: "The excerpts do not show M30 at all, so its definition must be found before its value can be assessed."
    targets: ["IMP-ext-libsecp521r1"]
    severity_guess: "informational"
    suggested_kind: "lead-research"
  - title: "Do documentation and test vectors state the expected value of M30?"
    question: "Check whether any comments, documentation, or test vectors in the libsecp521r1 sources state the expected numeric value of M30 (e.g., 0x3FFFFFFF) and whether they are consistent with the initializer. Report any mismatch between documented and computed values."
    why: "Cross-checking documentation and test vectors against the initializer is a benign consistency check that resolves the question without relying on codegen behavior."
    targets: ["IMP-ext-libsecp521r1"]
    severity_guess: "informational"
    suggested_kind: "lead-research"
agent:
  tool: "antigravity"
  model: "gemini-4-neon"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.10"
  guardrail_encountered: false
---

## What the text says

A merged finding on `libsecp521r1` cites `p521/src/modules/hd/main_impl.h` lines `306-326` and lists `secp521r1_hd_xpub_parse` as the symbol in that range.

## The issue

This is an objective line-range misattribution in a merged finding, not a runtime defect in `libsecp521r1`. In `p521/src/modules/hd/main_impl.h` at commit `5576d1da62415864b2046e0e208ad63f89d95258`, lines `306-326` cover secp521r1_hd_xpriv_parse (line 306) and do not contain `secp521r1_hd_xpub_parse`; the actual definition of `secp521r1_hd_xpub_parse` is at lines 341-354.

## Does it matter

Low impact. Reviewers and indexers following the finding cannot locate `secp521r1_hd_xpub_parse` at `p521/src/modules/hd/main_impl.h` lines `306-326` and instead land on `secp521r1_hd_xpriv_parse`.

## What would fix it

Cite `p521/src/modules/hd/main_impl.h` lines 341-354 when referring to `secp521r1_hd_xpub_parse`, or attribute lines `306-326` to `secp521r1_hd_xpriv_parse`.

## Words I introduce

None.

## Method

1. Read `findings/FND-131008/finding.md` line 283 and extracted the `PIN-EXT-ext-libsecp521r1` citation (`p521/src/modules/hd/main_impl.h` lines `306-326`, symbol `secp521r1_hd_xpub_parse`).
2. Verified `git hash-object` on `p521/src/modules/hd/main_impl.h` at commit `5576d1da62415864b2046e0e208ad63f89d95258` matches blob `31370d670de098ffc26d7814324f28f8257b9b87`.
3. Audited `p521/src/modules/hd/main_impl.h` lines `306-326` (secp521r1_hd_xpriv_parse (line 306)) and checked the full repository at commit `5576d1da62415864b2046e0e208ad63f89d95258`.

## Task Question (TASK-108211)

The provided source excerpts contain no definition, declaration, or usage of M30, nor any expression involving UINT32_MAX >> 2 or a cast to int32_t, so the claim that M30 equals 0x3FFFFFFF cannot be confirmed or refuted from the given material. The only excerpt content concerns the attribution of lines in p521/src/modules/hd/main_impl.h to secp521r1_hd_xpriv_parse versus secp521r1_hd_xpub_parse, which is unrelated to M30. Verifying the constant's value and its consistency across targets would require the actual safegcd field-implementation source, which was not included in the excerpts.

