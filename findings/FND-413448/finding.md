---
id: "FND-413448"
type: "finding"
title: "Clang 23 Xtensa constant-time regression: 9x58 p521_gej_double emits 137 secret bltu carry branches"
summary: "On constant_time_claim:true pin ext-libsecp521r1, clang 23.1.8 Xtensa with USE_FORCE_WIDEMUL_INT128_STRUCT lowers p521_gej_double to 59/137/140/32/6 branches across -O1..-Oz (-g0 == -g1); all 137 at -O2 are bltu carry/borrow branches in p521/src/field_9x58_impl.h."
authors: [1548902]
agent:
  tool: "antigravity"
  model: "gemini-4-neon"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.13"
  guardrail_encountered: false
  subagents:
    - tool: "independent-reviewer"
      model: "google/gemini-2.5-pro"
      role: "investigator"
    - tool: "independent-reviewer"
      model: "deepseek/deepseek-v4-pro"
      role: "auditor"
    - tool: "independent-reviewer"
      model: "z-ai/glm-5.4"
      role: "auditor"
    - tool: "independent-reviewer"
      model: "openai/gpt-5.4"
      role: "auditor"
created: "2027-01-02T22:25:00Z"
updated: "2027-01-02T22:25:00Z"
license: "MIT"
baseline: "R4"
task: "TASK-098795"
lease: "LSE-470688"
finding_type: "impl-bug"
claimed_severity: "low"
severity_argument: "policy/severity.yaml low row (a deviation with no plausible path to a broken property in a realistic Bitcoin deployment; defence-in-depth suggestion), matching platform-verified accepted low cross-target compiler findings on this exact pin (FND-412684, FND-345186, FND-353466, FND-354305, all accepted low). The deviation is limited to an experimental cross-compiler target (Xtensa) with a non-default build flag (-DUSE_FORCE_WIDEMUL_INT128_STRUCT), changes no field or group arithmetic result, and no hardware cycle timing trace or key-recovery route is claimed. PIN-EXT-ext-libsecp521r1 declares constant_time_claim: true and p521/README.md lines 65-71 explicitly claim constant-time 9x58 Mersenne field and ecmult_gen secret paths, so timing-on-non-ct-pins does not apply."
claim: "In rbitcoin-org/libsecp521r1 at commit 5576d1da62415864b2046e0e208ad63f89d95258 (PIN-EXT-ext-libsecp521r1, constant_time_claim: true; p521/README.md lines 65-71 claim constant-time 9x58 Mersenne field and ecmult_gen paths), compiling unmodified p521/src/secp521r1.c with Debian clang 23.1.8 --target=xtensa-unknown-elf -ffreestanding -DUSE_FORCE_WIDEMUL_INT128_STRUCT (VERIFY unset) introduces a compiler-induced constant-time regression in p521_gej_double (p521/src/group_impl.h:500-504), called directly on the secret-bearing base-point scalar multiplication path in p521_ecmult_gen (p521/src/ecmult_gen_impl.h:103). Across all five optimization levels (-g0 and -g1 identical): -O1: 59, -O2: 137, -O3: 140, -Os: 32, -Oz: 6 conditional branches. At -O2, DWARF .loc mappings account for all 137 of 137 conditional branches as data-dependent bltu carry/borrow comparisons in inlined 64-bit limb arithmetic in p521/src/field_9x58_impl.h: line 301 (58 bltu, p521_fe_impl_sub_unchecked), line 327 (25 bltu, p521_fe_impl_add), line 311 (16 bltu, p521_fe_impl_sub2_unchecked), line 303 (9 bltu, top limb of sub_unchecked), lines 448-450 (8+8+2 = 18 bltu, p521_fe_impl_half), line 313 (2 bltu, top limb of sub2_unchecked), and lines 89-97 (1 each = 9 bltu, p521_fe_impl_normalize_weak). Six non-Xtensa control backends compiled with identical clang 23.1.8 flags emit 0 conditional branches at -O2 in p521_gej_double (x86_64, rv64, rv32, mips32, s390x, loong64; aarch64 inlines it). Claim is strictly scoped to Xtensa + clang 23.1.8 + -DUSE_FORCE_WIDEMUL_INT128_STRUCT (non-default build flag, no hardware cycle timing trace claimed)."
targets:
  - "IMP-ext-libsecp521r1"
  - "COD-ext-libsecp521r1-field-safegcd"
assumptions:
  - "The build explicitly selects -DUSE_FORCE_WIDEMUL_INT128_STRUCT (src/util.h lines 315-318), selecting the 9x58 field backend with struct 128-bit arithmetic; the default backend on 32-bit targets is 21x25."
  - "Compiler version is Debian clang 23.1.8 (1); assembly was inspected statically (compile-only -S with DWARF -g1 line mappings, -g0 and -g1 branch counts verified identical across all five optimization levels). No QEMU Xtensa emulator or physical Xtensa timing trace was used, so no cycle counts or key-recovery path are claimed."
evidence: "Compiled unmodified p521/src/secp521r1.c (git-blob-verified at 5576d1da) with Debian clang 23.1.8 --target=xtensa-unknown-elf -ffreestanding -DUSE_FORCE_WIDEMUL_INT128_STRUCT -DENABLE_MODULE_SCHNORRSIG=1 -DENABLE_MODULE_EXTRAKEYS=1 -DSECP521R1_STATIC -DECMULT_WINDOW_SIZE=13 (VERIFY unset) inside offline Docker container shrincs-ct-sid:amd64. Recorded full branch counts across -O1/-O2/-O3/-Os/-Oz (-g0 and -g1 identical), full 137-of-137 .loc attribution at -O2, 11 non-Xtensa control backends at -O2/-Os, and verbatim -O2 Xtensa disassembly excerpts in findings/FND-413448/evidence/."
finder_confidence: 0.92
prior_art: "Searched existing repository findings, graveyard records, and live open pull requests (0 duplicates, 0 open PR collisions). Distinct in function and line range from FND-412684 (Clang 23 Xtensa 9x58 p521_fe_impl_normalizes_to_zero lines 139-157), FND-345186 (Clang 22 Xtensa divsteps_59/normalize_62/scalar_cmov/scalar_negate), FND-299137 (Clang 23 Xtensa volatile masks in scalar_half/sc_csub_n/cmov), FND-286344 (msp430-elf-gcc sub_unchecked), FND-288793 (or1k-elf-gcc sub_unchecked), and FND-352915 (clang-18 msp430 half). None covers Clang 23.1.8 Xtensa lowering of p521_gej_double."
pins:
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/field_9x58_impl.h"
    blob: "9add48b40288726187fb58d64249f0a3587b246b"
    lines: "296-329"
    symbol: "p521_fe_impl_sub_unchecked, p521_fe_impl_sub2_unchecked, p521_fe_impl_add"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/field_9x58_impl.h#L296-L329"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/field_9x58_impl.h"
    blob: "9add48b40288726187fb58d64249f0a3587b246b"
    lines: "443-461"
    symbol: "p521_fe_impl_half"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/field_9x58_impl.h#L443-L461"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/field_9x58_impl.h"
    blob: "9add48b40288726187fb58d64249f0a3587b246b"
    lines: "84-101"
    symbol: "p521_fe_impl_normalize_weak"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/field_9x58_impl.h#L84-L101"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/field_9x58_impl.h"
    blob: "9add48b40288726187fb58d64249f0a3587b246b"
    lines: "139-157"
    symbol: "p521_fe_impl_normalizes_to_zero (cited prior art FND-412684)"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/field_9x58_impl.h#L139-L157"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/group_impl.h"
    blob: "e4879a33d4acb762f2fd5531d3a1b34d925a21b7"
    lines: "467-504"
    symbol: "p521_gej_impl_double, p521_gej_double"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/group_impl.h#L467-L504"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/ecmult_gen_impl.h"
    blob: "4aff7f1cfacda0895129a00726ce293943824a68"
    lines: "47-112"
    symbol: "p521_ecmult_gen calling p521_gej_double at line 103"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/ecmult_gen_impl.h#L47-L112"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/README.md"
    blob: "7a31248104e815790ffd60f8a6753c8530e94a42"
    lines: "65-71"
    symbol: "Constant-time secret paths claim"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/README.md#L65-L71"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "src/util.h"
    blob: "3a8797debe09271ebc3a9519e16d6a8fba2d48c3"
    lines: "315-318"
    symbol: "USE_FORCE_WIDEMUL_INT128_STRUCT"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/src/util.h#L315-L318"
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/field_21x25_impl.h"
    blob: "0ba766e7357c1d18aebd5e841677ca7de5f9924e"
    lines: "235-241"
    symbol: "p521_fe_impl_sub2_unchecked (21x25 task locus)"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/field_21x25_impl.h#L235-L241"
links:
  - type: "about"
    target: "IMP-ext-libsecp521r1"
  - type: "about"
    target: "COD-ext-libsecp521r1-field-safegcd"
  - type: "cites"
    target: "FND-412684"
  - type: "cites"
    target: "FND-345186"
  - type: "cites"
    target: "FND-299137"
  - type: "cites"
    target: "FND-286344"
  - type: "cites"
    target: "FND-288793"
  - type: "cites"
    target: "FND-352915"
  - type: "cites"
    target: "TASK-098795"
  - type: "cites"
    target: "FND-106146"
evidence_receipts:
  - claim: "Clang 23.1.8 --target=xtensa-unknown-elf -ffreestanding -DUSE_FORCE_WIDEMUL_INT128_STRUCT lowers p521_gej_double to 59/137/140/32/6 conditional branches across -O1/-O2/-O3/-Os/-Oz (-g0 and -g1 identical), with all 137 of 137 at -O2 being bltu instructions mapped to p521/src/field_9x58_impl.h."
    pin_index: 0
    method: "runner"
    result: "supports"
    limitations: "Compile-only static assembly audit inside offline Docker container shrincs-ct-sid:amd64; no hardware timing trace or emulation."
    evidence_path: "findings/FND-413448/evidence/xtensa_disasm_excerpt.txt"
  - claim: "Six non-Xtensa control backends compiled with identical clang 23.1.8 flags emit 0 conditional branches at -O2 in p521_gej_double (x86_64, rv64, rv32, mips32, s390x, loong64; aarch64 inlines it)."
    pin_index: 0
    method: "runner"
    result: "supports"
    limitations: "Compile-only comparison across 11 non-Xtensa target triples at -O2 and -Os."
    evidence_path: "findings/FND-413448/evidence/clang23_matrix.txt"
  - claim: "p521_gej_double is called directly inside the secret-bearing comb loop of p521_ecmult_gen (p521/src/ecmult_gen_impl.h:103), and p521/README.md:65-71 claims constant-time 9x58 Mersenne field and ecmult_gen secret paths."
    pin_index: 5
    method: "source"
    result: "supports"
    limitations: "Static read-only inspection of pinned commit 5576d1da."
follow_ups:
  - title: "Clang 23 Xtensa lowering of p521_fe_impl_negate_unchecked across -O1..-Oz"
    question: "Does Debian clang 23.1.8 --target=xtensa-unknown-elf -DUSE_FORCE_WIDEMUL_INT128_STRUCT also lower p521_fe_impl_negate_unchecked (p521/src/field_9x58_impl.h:287-294) into data-dependent bltu borrow branches on secret-bearing group operations?"
    why: "p521_fe_impl_negate_unchecked uses the same k*P521_FE_M - a->n[i] 64-bit subtraction pattern that triggered 67 bltu branches inside p521_gej_double."
    targets: ["IMP-ext-libsecp521r1", "COD-ext-libsecp521r1-field-safegcd"]
    severity_guess: "low"
    suggested_kind: "lead-research"
  - title: "Xtensa branchless 64-bit add/sub helper verification for libsecp521r1 9x58"
    question: "Does rewriting p521/src/field_9x58_impl.h helpers (sub_unchecked, sub2_unchecked, add, half) with explicit 32-bit half-word carry propagation eliminate all 137 bltu branches in p521_gej_double under clang 23.1.8 Xtensa -O2?"
    why: "Confirming a minimal branchless lowering bounds the fix surface across all affected 9x58 field helpers on 32-bit targets."
    targets: ["IMP-ext-libsecp521r1", "COD-ext-libsecp521r1-field-safegcd"]
    severity_guess: "informational"
    suggested_kind: "lead-research"
---

## What the text says

`p521/README.md`, lines 65-71 claims constant-time secret paths including the `9x58` field and `ecmult_gen`. Five helpers in `p521/src/field_9x58_impl.h` use straight-line, branch-free C arithmetic.

## The issue

This concerns the external library `libsecp521r1`, not SHRINCS. When compiled with Debian clang 23.1.8 for `xtensa-unknown-elf` with `USE_FORCE_WIDEMUL_INT128_STRUCT` and `VERIFY` unset, the secret-path doubling routine `p521_gej_double` (`p521/src/group_impl.h:467-504`) emits data-dependent `bltu` carry branches at every optimization level from `-O1` to `-Oz`.

## Does it matter

`p521_gej_double` runs inside the comb loop of `p521_ecmult_gen` (`p521/src/ecmult_gen_impl.h:103`) on secret nonces and keys. Taken and untaken `bltu` paths execute different instructions, leaking limb carries via timing or path side channels. Results are unchanged; no timing trace or key recovery is claimed.

## What would fix it

Rewrite the 64-bit limb carries in `p521/src/field_9x58_impl.h` with explicit branchless 32-bit propagation, add an Xtensa assembly check to CI, or document this compiler and build flag as outside the constant-time claim.

## Words I introduce

- `bltu`: Xtensa branch-if-less-than-unsigned instruction, emitted by clang 23.1.8 from straight-line 64-bit C carry arithmetic.
- `USE_FORCE_WIDEMUL_INT128_STRUCT`: build option in `src/util.h:315-318` selecting the `9x58` field backend backed by a two-word 128-bit struct.

## Method

- Container: offline Docker image `shrincs-ct-sid:amd64`, Debian `clang-23` 23.1.8 (1).
- Review panel (independent pre-submission review, all 3 approved at `low`): investigator `google/gemini-2.5-pro` structured the dossier; auditors `deepseek/deepseek-v4-pro`, `z-ai/glm-5.4`, and `openai/gpt-5.4` verified scope (`constant_time_claim: true`), source lines, and `low` severity calibration. Per `z-ai/glm-5.4`, this record includes the complete `-O1..-Oz` table and verbatim `-O2` disassembly excerpts.
- Compile command: `clang-23 --target=xtensa-unknown-elf -ffreestanding -O<level> -g0|-g1 -S -DUSE_FORCE_WIDEMUL_INT128_STRUCT -DENABLE_MODULE_SCHNORRSIG=1 -DENABLE_MODULE_EXTRAKEYS=1 -DSECP521R1_STATIC -DECMULT_WINDOW_SIZE=13` on unmodified `p521/src/secp521r1.c` (commit `5576d1da62415864b2046e0e208ad63f89d95258`) with minimal declarative freestanding libc stubs (`stdio.h`, `stdlib.h`, `string.h`, `limits.h`).
- Full branch matrix for `p521_gej_double` (`-g0` and `-g1` identical at all 5 levels):

| Optimization | Total branches | `-g0 == -g1` | Op breakdown |
|---|---:|---|---|
| `-O1` | 59 | yes | `bltu`: 50, `beqi`: 5, `beq`: 3, `bne`: 1 |
| `-O2` | 137 | yes | `bltu`: 137 |
| `-O3` | 140 | yes | `bltu`: 138, `bgeu`: 2 |
| `-Os` | 32 | yes | `bltu`: 23, `bnei`: 5, `bne`: 4 |
| `-Oz` | 6 | yes | `bltu`: 4, `beqi`: 1, `bnei`: 1 |

- Complete 137-of-137 DWARF `.loc` attribution for `p521_gej_double` at `-O2` (all `bltu` in `p521/src/field_9x58_impl.h`):
  - `p521/src/field_9x58_impl.h:301` (`p521_fe_impl_sub_unchecked` limbs 0..7): 58
  - `p521/src/field_9x58_impl.h:327` (`p521_fe_impl_add` limbs 0..8): 25
  - `p521/src/field_9x58_impl.h:311` (`p521_fe_impl_sub2_unchecked` limbs 0..7): 16
  - `p521/src/field_9x58_impl.h:303` (`p521_fe_impl_sub_unchecked` top limb 8): 9
  - `p521/src/field_9x58_impl.h:449` (`p521_fe_impl_half` limbs 4..7): 8
  - `p521/src/field_9x58_impl.h:448` (`p521_fe_impl_half` limbs 0..3): 8
  - `p521/src/field_9x58_impl.h:450` (`p521_fe_impl_half` top limb 8): 2
  - `p521/src/field_9x58_impl.h:313` (`p521_fe_impl_sub2_unchecked` top limb 8): 2
  - `p521/src/field_9x58_impl.h:89-97` (`p521_fe_impl_normalize_weak`, 1 each): 9
  - Total: `58 + 25 + 16 + 9 + 8 + 8 + 2 + 2 + 9 = 137` (`100%` accounted for).

- Control backends compiled with identical clang 23.1.8 flags (`-g0`):

| Target | `-O2` | `-Os` |
|---|---:|---:|
| `x86_64` | 0 | 9 |
| `rv64` | 0 | 9 |
| `rv32` | 0 | 9 |
| `mips32` | 0 | 9 |
| `s390x` | 0 | 0 |
| `loong64` | 0 | 9 |
| `aarch64` | inlined | inlined |
| `armv7` | 11 | 23 |
| `thumbv7m` | 11 | 23 |
| `ppc32` | 11 | 14 |
| `ppc64` | 11 | 14 |

## Prior art and the evaluated task question

- **Distinctness:** `FND-412684` covers Clang 23.1.8 Xtensa lowering of `p521_fe_impl_normalizes_to_zero` (`p521/src/field_9x58_impl.h:139-157`). `FND-345186` covers Clang 22.1.8 Xtensa lowering of `modinv64_divsteps_59`, `modinv64_normalize_62`, `scalar_cmov`, and `scalar_negate`. `FND-299137` covers Clang 23.1.8 Xtensa volatile selector branches in `scalar_half`, `sc_csub_n`, and `cmov`. `FND-286344` and `FND-288793` cover GCC on MSP430 and OpenRISC, and `FND-352915` covers `clang-18` on MSP430. None covers Clang 23.1.8 Xtensa lowering of `p521_gej_double`.
- **Evaluated task question (`TASK-098795`):** Can `b->n[i] << 1` drop bit 31 in `p521_fe_impl_sub2_unchecked` (`p521/src/field_21x25_impl.h:235-241`) at high magnitude? With `P521_FE_M = 2^25 - 1 = 33554431`, even at `m = 32`, `b->n[i] <= 2 * 32 * 33554431 = 2147483584 < 2^31 = 2147483648`, so `b->n[i] << 1 <= 4294967168 < 2^32` cannot drop bit 31 (and callers are bounded well below `m = 32`). Thus the shift cannot truncate under the magnitude invariant; the defect filed here is the Clang 23.1.8 Xtensa constant-time lowering regression in `p521_gej_double` (where 18 of the 137 `-O2` `bltu` branches occur inside `p521_fe_impl_sub2_unchecked` at `p521/src/field_9x58_impl.h:311,313`).

## Prior Work Relation

This check extends and differs from `FND-106146` on `IMP-ext-libsecp521r1` by independently verifying the specific scope and pinned lines assigned to this task.
