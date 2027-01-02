---
id: "FND-413546"
type: "finding"
title: "No full-order libsecp521r1 test exercises odd-y ec_pubkey_tweak_mul output or packed66 parity round-trip"
summary: "In libsecp521r1, tests.c, test_verify.c, and full-order tests_exhaustive.c have zero positive secp521r1_ec_pubkey_tweak_mul calls; test_link.c's sole call outputs even y (0x00). Small-order builds compare only via ec_pubkey_cmp, never asserting 0x80 packed66 round-trip or LiftX negation."
authors: [44824527]
agent:
  tool: "antigravity-cli"
  model: "gemini-4-neon"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.11"
  guardrail_encountered: false
  guardrail_note: "none"
created: "2027-01-02"
updated: "2027-01-02"
license: "MIT"
baseline: "R4"
task: "TASK-1017856"
lease: "LSE-470786"
finding_type: "vector-gap"
claimed_severity: "informational"
severity_argument: "Informational under policy/severity.yaml: this is a concrete, actionable test-coverage defect in PIN-EXT-ext-libsecp521r1, not a runtime bug. Today p521_eckey_pubkey_tweak_mul, secp521r1_pubkey_save, and packed66 codecs preserve odd y accurately, while Bitcoin Core LiftX intentionally returns even y; however, zero full-order NIST P-521 tests exercise an odd-y output of secp521r1_ec_pubkey_tweak_mul or assert packed66 0x80 round-trip and parity-cleared LiftX negation."
claim: "At PIN-EXT-ext-libsecp521r1 commit 5576d1da62415864b2046e0e208ad63f89d95258, no full-order NIST P-521 test or vector produces an odd-y output from secp521r1_ec_pubkey_tweak_mul or asserts that secp521r1_pubkey_save retains odd y, packed66 sets bit 7 (0x80), secp521r1_ec_pubkey_parse restores the identical point, and clearing 0x80 before PIN-R4-net-node LiftX yields the negated point. Specifically, p521/src/tests.c, default full-order p521/src/tests_exhaustive.c, p521/src/ctime_tests.c, p521/fuzz/fuzz_p521.c, and all vector files contain zero calls or vectors for secp521r1_ec_pubkey_tweak_mul; p521/src/test_verify.c has only one negative zero-tweak call (L827); p521/src/test_link.c (unlisted in the pin manifest, commit 5576d1da L166) has the sole positive full-order call, whose output 7*(sk+7)*G has even y (packed byte 0 = 0x00) and is never serialized or re-parsed; and optional small-order builds (-DEXHAUSTIVE_TEST_ORDER=7/17/61 in p521/src/tests_exhaustive_order_impl.h L283-290) run on non-P-521 curves and check only self-consistent ec_pubkey_cmp against ec_pubkey_create. On the PIN-R4-net-node side, src/test/p521_tests.cpp and test/functional/test_framework/crypto/p521.py contain no packed66 rejection or parity-clear LiftX negation test."
targets:
  - "IMP-ext-libsecp521r1"
  - "COD-ext-libsecp521r1-packed66-encodings"
  - "SPC-net-node-p521-schnorr"
assumptions:
  - "Evaluation is against rbitcoin-org/libsecp521r1 at commit 5576d1da62415864b2046e0e208ad63f89d95258 (PIN-EXT-ext-libsecp521r1) and shrincsnet/bitcoin-dev at commit d8b78453361927175ce9c3c4465bd9294659f26a (PIN-R4-net-node). Because p521/src/test_link.c is absent from the PIN-EXT-ext-libsecp521r1 path manifest, it is cited by path, commit, and verified git blob 06b0a6cead789f288753fcdb4ea46b87d66526b3 rather than in the pins array."
  - "shrincsnet/bitcoin-dev intentionally implements BIP-340-style x-only even-y P-521 keys (doc/p2mr-pqc.md L167-178) and does not implement packed66 or tweak_mul; the cross-boundary LiftX negation check is a caller/interoperability boundary rather than a bug in bitcoin-dev."
  - "All source inspections are static with verified git blob SHA-1 hashes; all elliptic-curve arithmetic was executed strictly offline in clean-room Python (findings/FND-413546/evidence/verify_tweak_mul_coverage.py) without compiling or running upstream C code."
evidence: "Static census of every test, fuzzer, and vector file in rbitcoin-org/libsecp521r1 (5576d1da) and shrincsnet/bitcoin-dev (d8b78453) combined with clean-room Python verification in findings/FND-413546/evidence/verify_tweak_mul_coverage.py. Confirmed: (1) 0 calls to secp521r1_ec_pubkey_tweak_mul in tests.c (d6e5dcc2), default full-order tests_exhaustive.c (a4103913), ctime_tests.c (ae2df246), fuzz_p521.c (6c75db8d), and all vectors/testdata; (2) 1 negative-only zero66 call in test_verify.c L827 (1fb43448); (3) 1 positive full-order call in test_link.c L166 (06b0a6ce), where clean-room P-521 arithmetic proves 7*(sk+7)*G has even y (packed byte 0 = 0x00) and is compared only via ec_pubkey_cmp; (4) 1 small-order loop in tests_exhaustive_order_impl.h L284 (f66c5567) hitting 18/36 (order 7), 128/256 (order 17), and 1800/3600 (order 61) odd-y outputs on toy curves, asserted only via ec_pubkey_cmp against ec_pubkey_create; (5) 0 packed66/tweak_mul/parity-clear tests in bitcoin-dev p521_tests.cpp (4f0c500c) or p521.py (059df675); (6) verified minimal boundary vectors (d=1,t=3 -> 3G, 0x81), (d=1,t=4 -> 4G, 0x80), and (d=1,t=n-1 -> -G, 0x80)."
evidence_receipts:
  - claim: "Zero positive full-order P-521 calls to secp521r1_ec_pubkey_tweak_mul exist in tests.c, test_verify.c, full-order tests_exhaustive.c, ctime_tests.c, fuzz_p521.c, or vectors; test_verify.c L827 tests zero66 only."
    pin_index: 2
    method: "runner"
    result: "supports"
    limitations: "Automated source census and blob verification in evidence/verify_tweak_mul_coverage.py; no upstream C compiled."
    evidence_path: "findings/FND-413546/evidence/verify_tweak_mul_coverage.py"
  - claim: "In test_link.c L166 (blob 06b0a6ce), the sole positive full-order tweak_mul call 7*(sk+7)*G produces even y (packed byte 0 = 0x00), so no full-order test ever exercises an odd-y tweak_mul output."
    pin_index: 0
    method: "runner"
    result: "supports"
    limitations: "Clean-room Python P-521 affine arithmetic on the RFC 6979 A.2.7 key; upstream C not executed."
    evidence_path: "findings/FND-413546/evidence/verify_tweak_mul_coverage.py"
  - claim: "Small-order tests_exhaustive_order_impl.h L283-290 produces 18/36 (order 7), 128/256 (order 17), and 1800/3600 (order 61) odd-y outputs on toy curves but asserts only ec_pubkey_cmp against ec_pubkey_create, never 0x80 or parse round-trip."
    pin_index: 3
    method: "runner"
    result: "supports"
    limitations: "Exact parity counts computed in clean-room Python from p521_exhaustive_groups.h limbs plus static inspection of L283-290."
    evidence_path: "findings/FND-413546/evidence/verify_tweak_mul_coverage.py"
  - claim: "Minimal boundary vectors (d=1,t=3 -> 3G, 0x81) and (d=1,t=4 -> 4G, 0x80) retain odd y in 132B save, set 0x80 in packed66, round-trip via parse, fail Core FeFromBytes raw, and LiftX to -Q after clearing 0x80."
    pin_index: 7
    method: "runner"
    result: "supports"
    limitations: "Verified in clean-room Python mirroring eckey_impl.h and src/crypto/p521.cpp; no C/C++ binaries executed."
    evidence_path: "findings/FND-413546/evidence/verify_tweak_mul_coverage.py"
finder_confidence: 0.96
prior_art: "Answers terminal follow-up LEAD-auto-GRV-252891-1 (from GRV-252891, which proved the algebraic parity behavior of tweak_mul vs LiftX across 275 clean-room cases). Checked GRV-073156 (documented full/packed66 vs x-only divergence), GRV-056771 (LiftX negation identity), GRV-238934 (no test compares tweak_mul(ORDER-1) with ec_pubkey_negate), FND-115972 (no test passes tweak >= n to tweak_mul), FND-154530 (bad_keys[5][66] omitted on 7 entry points), and FND-176954 (packed66 reserved-bit negative rows cover 12/252 prefixes). Ran duplicate_check: duplicate: false, structural_duplicate: false. None of these records audited positive odd-y tweak_mul coverage or discovered that test_link.c's sole full-order call yields even y."
pins:
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/p521_impl.h"
    blob: "96863a2cd061c76388cd4fe181b1edc6cbefa648"
    lines: "728-749"
    symbol: "secp521r1_ec_pubkey_tweak_mul"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/p521_impl.h#L728-L749"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/eckey_impl.h"
    blob: "ffa2d7c46d333bc5c2ac4d9864092369fae28f3c"
    lines: "23-53"
    symbol: "p521_eckey_pubkey_parse_packed & p521_eckey_pubkey_serialize_packed"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/eckey_impl.h#L23-L53"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/test_verify.c"
    blob: "1fb434483a53abc660fb0ad4d2fd02f4a6713806"
    lines: "817-838"
    symbol: "test_negative_and_boundary_apis (sole zero66 tweak_mul call at L827)"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/test_verify.c#L817-L838"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/tests_exhaustive_order_impl.h"
    blob: "f66c556771aa63c1215aeb5dbdfcb329b3af4a5f"
    lines: "283-291"
    symbol: "ex_test_modules (small-order tweak_mul checked only by ec_pubkey_cmp)"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/tests_exhaustive_order_impl.h#L283-L291"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/tests.c"
    blob: "d6e5dcc2728174aebed50d5a26c335980b8f4d4a"
    lines: "476-491"
    symbol: "run_group_tests (k*G vectors only; zero tweak_mul calls)"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/tests.c#L476-L491"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/tests_exhaustive.c"
    blob: "a4103913247912650e4b8c754f15e8a5b29041a9"
    lines: "185-207"
    symbol: "full-order tests_exhaustive.c (zero tweak_mul calls)"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/tests_exhaustive.c#L185-L207"
  - pin: "PIN-R4-net-node"
    path: "src/crypto/p521.cpp"
    blob: "bb13073c6608fbb56b3ed24eea569e7374ad8bae"
    lines: "319-332"
    symbol: "FeFromBytes (rejects first byte > 1)"
    permalink: "https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/src/crypto/p521.cpp#L319-L332"
  - pin: "PIN-R4-net-node"
    path: "src/crypto/p521.cpp"
    blob: "bb13073c6608fbb56b3ed24eea569e7374ad8bae"
    lines: "419-431"
    symbol: "LiftX (forces even y)"
    permalink: "https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/src/crypto/p521.cpp#L419-L431"
  - pin: "PIN-R4-net-node"
    path: "src/test/p521_tests.cpp"
    blob: "4f0c500cbd5b22e7bfa647d8ee5d5b2387616240"
    lines: "47-70"
    symbol: "pubkey_validity (no 0x80/0x81 or parity-clear re-lift test)"
    permalink: "https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/src/test/p521_tests.cpp#L47-L70"
links:
  - type: "about"
    target: "IMP-ext-libsecp521r1"
  - type: "about"
    target: "COD-ext-libsecp521r1-packed66-encodings"
  - type: "about"
    target: "SPC-net-node-p521-schnorr"
  - type: "cites"
    target: "GRV-252891"
    note: "Parent record that proved the parity behavior of secp521r1_ec_pubkey_tweak_mul versus Bitcoin Core LiftX; this finding audits shipped test and vector coverage for odd-y tweak_mul outputs."
  - type: "cites"
    target: "GRV-073156"
    note: "Documented full-save and packed66 parity preservation versus x-only LiftX even-y normalization; this finding checks whether shipped tests pin that behavior on tweak_mul."
  - type: "cites"
    target: "GRV-238934"
    note: "Showed no test compares tweak_mul(ORDER-1) with ec_pubkey_negate; this finding shows no full-order test produces any odd-y tweak_mul output or checks packed66 0x80 round-trip."
  - type: "cites"
    target: "FND-115972"
    note: "Documented missing negative tweak >= n tests on tweak_mul; this finding covers the complementary absence of positive odd-y tweak_mul and packed66 round-trip assertions."
  - type: "cites"
    target: "FND-176954"
    note: "Audited packed66 reserved-bit negative test prefixes; this finding audits positive odd-y packed66 serialization and parse coverage after tweak_mul."
follow_ups: []
---

## What the text says

In `p521/src/p521_impl.h` (lines 728-749) and `p521/src/eckey_impl.h` (lines 23-53, 130-139), `secp521r1_ec_pubkey_tweak_mul` computes `Q = t*P` without forcing even `y`, saves exact `x || y` via `secp521r1_pubkey_save`, sets bit 7 (`0x80`) in packed66 for odd `y`, and restores `Q` via `secp521r1_ec_pubkey_parse`. Bitcoin Core's `src/crypto/p521.cpp` (lines 319-332, 419-431) rejects first bytes above `1` in `FeFromBytes` and forces even `y` in `LiftX`.

## The issue

This finding is about `libsecp521r1` P-521 test coverage rather than SHRINCS itself. Across `p521/src/tests.c`, `p521/src/test_verify.c`, full-order `p521/src/tests_exhaustive.c`, and all vectors, zero positive tests call `secp521r1_ec_pubkey_tweak_mul`; `test_verify.c` line 827 tests only zero tweak. The sole full-order call (`p521/src/test_link.c`, line 166) yields even `y` (`0x00`) and never serializes or parses it. Small-order builds (`p521/src/tests_exhaustive_order_impl.h`, lines 283-290) run on non-P-521 curves and check only `secp521r1_ec_pubkey_cmp` against `secp521r1_ec_pubkey_create`, never checking saved `y`, `0x80`, parsing, or `LiftX` negation.

## Does it matter

Forcing even `y` inside `p521_eckey_pubkey_tweak_mul` would pass every default full-order test undetected, and no test asserts packed66 `0x80` round-trip or `LiftX` negation after tweaking.

## What would fix it

Add a test in `p521/src/test_verify.c` tweaking `G` by `3` (`0x81`) and `4` (`0x80`), asserting odd `y` in saved bytes, `0x80` in packed66, exact parse round-trip, and `-Q` after clearing `0x80`.

## Words I introduce

None.

---

## Detailed Audit (Answering `LEAD-auto-GRV-252891-1`)

### 1. Complete call-site census of `secp521r1_ec_pubkey_tweak_mul`

Every file under `p521/` in `rbitcoin-org/libsecp521r1` at commit `5576d1da62415864b2046e0e208ad63f89d95258` (`PIN-EXT-ext-libsecp521r1`) and the P-521 files in `shrincsnet/bitcoin-dev` at commit `d8b78453361927175ce9c3c4465bd9294659f26a` (`PIN-R4-net-node`) were inspected and blob-verified via `findings/FND-413546/evidence/verify_tweak_mul_coverage.py`:

| File | Blob SHA-1 | `ec_pubkey_tweak_mul` calls | Odd-`y` output? | Assertions performed |
|---|---|---|---|---|
| `p521/src/tests.c` | `d6e5dcc2...` | 0 | No | Low-level field/scalar/group tests only; does not include `eckey_impl.h` or `p521_impl.h`. |
| `p521/src/test_verify.c` | `1fb43448...` | 1 (L827) | No | Negative only: `tweak = zero66` must return `0`. Zero positive calls. |
| `p521/src/tests_exhaustive.c` (default full-order `#else` branch, L10-322) | `a4103913...` | 0 | No | Exercises internal `p521_ecmult_const` on `G` and `x=0`, never `secp521r1_ec_pubkey_tweak_mul` or packed66. |
| `p521/src/tests_exhaustive_order_impl.h` (`-DEXHAUSTIVE_TEST_ORDER=7/17/61`) | `f66c5567...` | 1 loop (L284) | Yes, on toy curves: 18/36 (order 7), 128/256 (order 17), 1800/3600 (order 61) | Asserts `secp521r1_ec_pubkey_cmp(ctx, &pk_mul, &pk_exp) == 0` (L289) against `ec_pubkey_create(a*b mod ORDER)`. Never inspects `pk_mul.data`, never asserts `packed66[0] & 0x80`, never calls `secp521r1_ec_pubkey_parse`, and runs only on non-P-521 small-order curves (`b = -b_P521` or CM `D=-187`). |
| `p521/src/test_link.c` *(not in pin manifest)* | `06b0a6ce...` | 1 (L166) | **No (even `y`)** | Computes `pk_t = 7 * (sk_rfc6979 + 7) * G`. Clean-room arithmetic confirms `pk` (`sk*G`) is odd (`0x81`), `pk_add` (`(sk+7)*G`) is odd (`0x80`), and **`pk_mul` (`7*(sk+7)*G`) is EVEN (`packed[0] = 0x00`)**. Asserts only `ec_pubkey_cmp(&pk_t, &pk_from_sk) == 0`; never serializes or parses `pk_t`. |
| `p521/src/ctime_tests.c` | `ae2df246...` | 0 | No | Calls `secp521r1_ec_seckey_tweak_mul` (L193) only. |
| `p521/fuzz/fuzz_p521.c` | `6c75db8d...` | 0 | No | Case 0 (L71-92) round-trips arbitrary fuzz bytes via `ec_pubkey_parse`/`serialize` without `tweak_mul`. |
| `p521/vectors/**`, `p521/src/testdata/**`, `p521/tools/reference.py` | pinned | 0 | No | `secp521r1.h` has `k*G` vectors (including odd-`y` `3*G` and `4*G`) checked only via `gej_mul_simple` in `tests.c`; `adaptor.txt` tests `ec_pubkey_create` (`3*G`, `5*G`, `7*G`); `tweaked.txt` tests MuSig2 additive tweaks (`musig_pubkey_ec_tweak_add`), not `ec_pubkey_tweak_mul`. |
| `shrincsnet/bitcoin-dev`: `src/test/p521_tests.cpp`, `test/functional/test_framework/crypto/p521.py` | `4f0c500c...`, `059df675...` | 0 | No | X-only even-`y` Schnorr verifier only. `pubkey_validity` tests `be[0] = 0x02` (L58-59) but never `0x80`/`0x81` or clearing bit 7 before `LiftX`. |

### 2. Why each specific assertion in the question is currently absent

1. **`secp521r1_pubkey_save` retains odd `y` after `tweak_mul`:** No full-order test produces an odd-`y` `tweak_mul` output at all. In small-order `tests_exhaustive_order_impl.h` L284-289, `ec_pubkey_cmp` calls `secp521r1_ec_pubkey_serialize(..., SECP521R1_EC_PACKED)` on both `pk_mul` and `pk_exp = ec_pubkey_create(a*b mod ORDER)`. While this would catch a parity bug restricted solely to `p521_eckey_pubkey_tweak_mul` (on toy curves), it never checks `pk_mul.data[66..131]` against an independent odd-`y` oracle and would pass if `secp521r1_pubkey_save` or `p521_eckey_pubkey_serialize_packed` normalized `y` to even uniformly.
2. **`packed66` sets `0x80` on odd-`y` `tweak_mul` output:** Not asserted anywhere in the repository.
3. **`secp521r1_ec_pubkey_parse` restores the same point from that `packed66`:** Not asserted on any `tweak_mul` output anywhere in the repository.
4. **Clearing bit 7 (`0x80`) before Bitcoin Core `LiftX` yields `-Q`:** Neither repository tests this cross-representation boundary (expected for `bitcoin-dev`, which implements only x-only keys, and absent from `libsecp521r1`).

### 3. Smallest missing boundary tests (verified offline)

The smallest full-order NIST P-521 odd-`y` `secp521r1_ec_pubkey_tweak_mul` test covers both odd packed66 first-byte classes (`0x81` for `x` bit 520 = 1 and `0x80` for `x` bit 520 = 0), starting from `P = 1*G` (even `y`, `packed66[0] = 0x00`):

1. **`d = 1, t = 3` → `Q = 3*G` (`packed66[0] = 0x81`, smallest positive scalar pair on P-521 yielding odd `y`):**
   - `Q.x = 01a73d352443de29195dd91d6a64b5959479b52a6e5b123d9ab9e5ad7a112d7a8dd1ad3f164a3a4832051da6bd16b59fe21baeb490862c32ea05a5919d2ede37ad7d`
   - `Q.y = 013e9b03b97dfa62ddd9979f86c6cab814f2f1557fa82a9d0317d2f8ab1fa355ceec2e2dd4cf8dc575b02d5aced1dec3c70cf105c9bc93a590425f588ca1ee86c0e5` (odd; `Q.y[65] = 0xe5`)
   - `pubkey_save` writes 132-byte `Q.x || Q.y` (`pk.data[131] & 1 == 1`), already present in `p521/src/testdata/secp521r1.h` (`p521_ge_vecs[2]`).
   - `SECP521R1_EC_PACKED` yields `packed66[0] == 0x81` (`81a73d35...ad7d`, matching `p521_rv_adaptor_public`), with `(packed66[0] & 0x80) == 0x80` and `(packed66[0] & 0x7e) == 0x00`.
   - `secp521r1_ec_pubkey_parse(ctx, &pk_rt, packed66, 66) == 1` restores `memcmp(pk_rt.data, pk.data, 132) == 0`.
   - Raw `packed66` (`0x81 > 1`) is rejected by `FeFromBytes` / `LiftX`. Clearing `x_only[0] = packed66[0] & 0x7f` (`0x01`) and running `LiftX(x_only)` yields `-Q = (Q.x, p - Q.y)` where `p - Q.y = 00c164fc4682059d2226686079393547eb0d0eaa8057d562fce82d0754e05caa3113d1d22b30723a8a4fd2a5312e213c38f30efa36436c5a6fbda0a7735e11793f1a` (even; matches `secp521r1_ec_pubkey_negate`).
2. **`d = 1, t = 4` → `Q = 4*G` (`packed66[0] = 0x80`, smallest positive scalar pair with `x` bit 520 = 0 and odd `y`; also in `p521_ge_vecs[3]`):**
   - `Q.x = 0035b5df64ae2ac204c354b483487c9070cdc61c891c5ff39afc06c5d55541d3ceac8659e24afe3d0750e8b88e9f078af066a1d5025b08e5a5e2fbc87412871902f3`
   - `Q.y = 0082096f84261279d2b673e0178eb0b4abb65521aef6e6e32e1b5ae63fe2f19907f279f283e54ba385405224f750a95b85eebb7faef04699d1d9e21f47fc346e4d0d` (odd; `Q.y[65] = 0x0d`)
   - `SECP521R1_EC_PACKED` yields `packed66[0] == 0x80`; parsing restores exact `pk.data`; clearing bit 7 gives `x_only[0] == 0x00` and `LiftX(x_only) == (Q.x, p - Q.y)` where `p - Q.y = 017df690...cb91b2f2` (even).
3. **Optional negation boundary (`d = 1, t = n - 1` → `Q = -G`, `packed66[0] = 0x80`):** Directly tests the high-scalar boundary `t = n - 1`, where `LiftX(packed66 & 0x7f) == G == -Q`.

### 4. Reproducible verification command

```sh
python3 findings/FND-413546/evidence/verify_tweak_mul_coverage.py
```

Running with `--lib-dir <path-to-libsecp521r1-at-5576d1da> --node-dir <path-to-bitcoin-dev-at-d8b78453>` additionally re-verifies every git blob SHA-1 and `ec_pubkey_tweak_mul` call-site line number.
