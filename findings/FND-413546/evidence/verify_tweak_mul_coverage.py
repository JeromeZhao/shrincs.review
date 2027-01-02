#!/usr/bin/env python3
"""Clean-room verification of odd-y secp521r1_ec_pubkey_tweak_mul coverage and boundary vectors.

Runs strictly offline using only Python stdlib big-int arithmetic on NIST P-521
and the small-order exhaustive curves from p521/src/curves/p521_exhaustive_groups.h.
"""
import argparse
import hashlib
import json
import os
import re

P = (1 << 521) - 1
B = 0x0051953EB9618E1C9A1F929A21A0B68540EEA2DA725B99B315F3B8B489918EF109E156193951EC7E937B1652C0BD3BB1BF073573DF883D2C34F1EF451FD46B503F00
N = 0x01FFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFA51868783BF2F966B7FCC0148F709A5D03BB5C9B8899C47AEBB6FB71E91386409
GX = 0x00C6858E06B70404E9CD9E3ECB662395B4429C648139053FB521F828AF606B4D3DBAA14B5E77EFE75928FE1DC127A2FFA8DE3348B3C1856A429BF97E7E31C2E5BD66
GY = 0x011839296A789A3BC0045C8A5FB42C7D1BD998F54449579B446817AFBD17273E662C97EE72995EF42640C550B9013FAD0761353C7086A272C24088BE94769FD16650
G = (GX, GY)


def pt_add(p1, p2):
    if p1 is None:
        return p2
    if p2 is None:
        return p1
    x1, y1 = p1
    x2, y2 = p2
    if x1 == x2:
        if (y1 + y2) % P == 0:
            return None
        lam = (3 * x1 * x1 - 3) * pow(2 * y1, -1, P) % P
    else:
        lam = (y2 - y1) * pow(x2 - x1, -1, P) % P
    x3 = (lam * lam - x1 - x2) % P
    y3 = (lam * (x1 - x3) - y1) % P
    return (x3, y3)


def pt_mul(k, pt):
    r = None
    q = pt
    while k > 0:
        if k & 1:
            r = pt_add(r, q)
        q = pt_add(q, q)
        k >>= 1
    return r


def on_curve(pt, curve_b=B):
    x, y = pt
    return (y * y - (pow(x, 3, P) - 3 * x + curve_b)) % P == 0


def pubkey_save_132(pt):
    return pt[0].to_bytes(66, "big") + pt[1].to_bytes(66, "big")


def encode_packed66(pt):
    b = bytearray(pt[0].to_bytes(66, "big"))
    if pt[1] & 1:
        b[0] |= 0x80
    return bytes(b)


def parse_packed66(pub66, curve_b=B):
    if len(pub66) != 66 or (pub66[0] & 0x7E) != 0:
        return None
    y_odd = (pub66[0] >> 7) & 1
    xbuf = bytes([pub66[0] & 0x01]) + pub66[1:]
    x = int.from_bytes(xbuf, "big")
    if x >= P:
        return None
    rhs = (pow(x, 3, P) - 3 * x + curve_b) % P
    y = pow(rhs, (P + 1) >> 2, P)
    if (y * y) % P != rhs:
        return None
    if (y & 1) != y_odd:
        y = P - y
    return (x, y)


def core_fe_from_bytes(be):
    if len(be) != 66 or be[0] > 1:
        return None
    val = int.from_bytes(be, "big")
    if val >= P:
        return None
    return val


def core_lift_x(be):
    x = core_fe_from_bytes(be)
    if x is None:
        return None
    rhs = (pow(x, 3, P) - 3 * x + B) % P
    y = pow(rhs, (P + 1) >> 2, P)
    if (y * y) % P != rhs:
        return None
    if y & 1:
        y = P - y
    return (x, y)


def limbs9x58(ls):
    v = 0
    for i, w in enumerate(ls):
        v |= w << (58 * i)
    return v


def git_blob_sha1(path):
    data = open(path, "rb").read()
    hdr = f"blob {len(data)}\0".encode()
    return hashlib.sha1(hdr + data).hexdigest()


def verify_test_link_parity():
    sk = int(
        "00fad06daa62ba3b25d2fb40133da757205de67f5bb0018fee8c86e1b68c7e75"
        "caa896eb32f1f47c70855836a6d16fcc1466f6d8fbec67db89ec0c08b0e996b83538",
        16,
    )
    pk = pt_mul(sk, G)
    pk_add = pt_mul((sk + 7) % N, G)
    pk_mul = pt_mul(((sk + 7) * 7) % N, G)
    assert on_curve(pk) and on_curve(pk_add) and on_curve(pk_mul)
    assert (pk[1] & 1) == 1 and encode_packed66(pk)[0] == 0x81
    assert (pk_add[1] & 1) == 1 and encode_packed66(pk_add)[0] == 0x80
    assert (pk_mul[1] & 1) == 0 and encode_packed66(pk_mul)[0] == 0x00
    return {
        "pk_y_odd": bool(pk[1] & 1),
        "pk_packed0": f"0x{encode_packed66(pk)[0]:02x}",
        "pk_add_y_odd": bool(pk_add[1] & 1),
        "pk_add_packed0": f"0x{encode_packed66(pk_add)[0]:02x}",
        "pk_mul_y_odd": bool(pk_mul[1] & 1),
        "pk_mul_packed0": f"0x{encode_packed66(pk_mul)[0]:02x}",
    }


def verify_exhaustive_groups():
    groups = {
        7: (
            limbs9x58([0x0BAE02B94AFC0FF, 0x3081DF0B4F2C384, 0x3F42C44E40F8CA8, 0x2B84E05B213A6B4, 0x2710EF61EA9E6C6, 0x1933A8311D2DD9B, 0x3ABF115D258DA46, 0x19781B597797D25, 0x1AE6AC1469E71E3]),
            limbs9x58([0x0C396AEFC97CFB7, 0x0387F5AD8C56DCF, 0x21915870D9D5694, 0x156E96E8B350BC0, 0x057999545E7AD05, 0x0E37DE7A89C61CE, 0x329EA3925B7EB3E, 0x30B534DA88E8D0E, 0x1F6338CEBE30E7B]),
            limbs9x58([0x10BC8B1F3998A41, 0x282B0F2EA891C58, 0x3C5BB0B4C093D68, 0x153350C74578259, 0x1552B5ECAC5851A, 0x2B13856E0DF7A50, 0x01BF3EEDAA7D83E, 0x2B5921A389499C2, 0x16CBE50C81EE4C2]),
        ),
        17: (
            limbs9x58([0x2A5261C7AFCE91A, 0x042232D33C733C9, 0x134871ACB27B735, 0x1A8C290F1DE7E77, 0x3CCE887C5825F32, 0x2956779DBD010FC, 0x0E306B0186C9D2F, 0x1894CE691368DBC, 0x04A72F1B71F4B04]),
            limbs9x58([0x0137B7231BFEBEA, 0x35FCE3E6C25A07E, 0x2000639C3623177, 0x39B5E57FEAD7FE4, 0x0034E343C870A47, 0x2FF73101B481FBD, 0x35C84B69FA1203C, 0x167DAAEEC6EB153, 0x13D6F58FD4D0346]),
            limbs9x58([0x3055E72399C9861, 0x34D01966A3251DC, 0x00B83B178BDA584, 0x0518EBF04E23733, 0x1D5050A71398F02, 0x2FEDDB5B31D68F0, 0x13617EC3BAE6D24, 0x1290F4FEE56B4F0, 0x0A1D7C70B1D1815]),
        ),
        61: (
            limbs9x58([0x2A5261C7AFCE91A, 0x042232D33C733C9, 0x134871ACB27B735, 0x1A8C290F1DE7E77, 0x3CCE887C5825F32, 0x2956779DBD010FC, 0x0E306B0186C9D2F, 0x1894CE691368DBC, 0x04A72F1B71F4B04]),
            limbs9x58([0x344C6B09DF59F7A, 0x08074194D763626, 0x1646E7A4A5AF5B4, 0x23B3401134199E4, 0x3CCDCC368BE8A95, 0x28A139361113AB1, 0x0EAFA8DBDB5A574, 0x1E8E3F3B16D11BB, 0x00A59D50D14D8A5]),
            limbs9x58([0x077BA70E6C45B7A, 0x11EFBDBDE37C1BE, 0x0CDE55CD04D77A9, 0x1671A83A60C015C, 0x19C9914C5066216, 0x3F7A96A9180F1CB, 0x093CB1317C99B2F, 0x1DB8DC0C7630DE8, 0x112448B85526B44]),
        ),
    }
    out = {}
    for order, (cb, gx, gy) in groups.items():
        gen = (gx, gy)
        assert on_curve(gen, cb)
        pts = [None]
        cur = None
        for _ in range(1, order):
            cur = pt_add(cur, gen)
            pts.append(cur)
        assert pt_add(cur, gen) is None
        odd_pts = sum(1 for k in range(1, order) if pts[k][1] & 1)
        odd_pairs = sum(
            1
            for a in range(1, order)
            for b in range(1, order)
            if pts[(a * b) % order][1] & 1
        )
        out[str(order)] = {
            "odd_points": odd_pts,
            "total_nonzero_points": order - 1,
            "odd_tweak_mul_pairs": odd_pairs,
            "total_pairs": (order - 1) ** 2,
        }
    return out


def verify_minimal_boundary_vectors():
    cases = [("d=1,t=3 (3G)", 1, 3), ("d=1,t=4 (4G)", 1, 4), ("d=1,t=n-1 (-G)", 1, N - 1)]
    results = []
    for label, d, t in cases:
        P_in = pt_mul(d, G)
        Q = pt_mul(t, P_in)
        assert on_curve(Q) and (Q[1] & 1) == 1
        save132 = pubkey_save_132(Q)
        assert (save132[131] & 1) == 1
        p66 = encode_packed66(Q)
        assert (p66[0] & 0x80) == 0x80 and (p66[0] & 0x7E) == 0
        rt = parse_packed66(p66)
        assert rt == Q and pubkey_save_132(rt) == save132
        assert core_fe_from_bytes(p66) is None and core_lift_x(p66) is None
        x_only = bytes([p66[0] & 0x7F]) + p66[1:]
        lifted = core_lift_x(x_only)
        neg_Q = (Q[0], P - Q[1])
        assert lifted == neg_Q and (lifted[1] & 1) == 0
        results.append(
            {
                "case": label,
                "packed66_byte0": f"0x{p66[0]:02x}",
                "x_only_byte0": f"0x{x_only[0]:02x}",
                "Qx_hex": Q[0].to_bytes(66, "big").hex(),
                "Qy_hex": Q[1].to_bytes(66, "big").hex(),
                "neg_Qy_hex": neg_Q[1].to_bytes(66, "big").hex(),
                "packed66_hex": p66.hex(),
                "save132_retains_odd_y": True,
                "packed66_roundtrip_exact": True,
                "raw_packed66_rejected_by_core": True,
                "cleared_lift_x_equals_neg_Q": True,
            }
        )
    return results


def audit_tree(lib_dir, node_dir):
    lib_files = [
        "p521/src/tests.c",
        "p521/src/test_verify.c",
        "p521/src/tests_exhaustive.c",
        "p521/src/tests_exhaustive_order_impl.h",
        "p521/src/test_link.c",
        "p521/src/ctime_tests.c",
        "p521/fuzz/fuzz_p521.c",
    ]
    lib_audit = {}
    for rel in lib_files:
        fp = os.path.join(lib_dir, rel)
        txt = open(fp, "r", encoding="utf-8").read()
        lines = [
            i + 1
            for i, line in enumerate(txt.splitlines())
            if "ec_pubkey_tweak_mul(" in line
        ]
        lib_audit[rel] = {
            "blob": git_blob_sha1(fp),
            "ec_pubkey_tweak_mul_call_lines": lines,
        }
    node_files = [
        "src/crypto/p521.cpp",
        "src/test/p521_tests.cpp",
        "test/functional/test_framework/crypto/p521.py",
        "doc/p2mr-pqc.md",
    ]
    node_audit = {}
    for rel in node_files:
        fp = os.path.join(node_dir, rel)
        txt = open(fp, "r", encoding="utf-8").read()
        node_audit[rel] = {
            "blob": git_blob_sha1(fp),
            "mentions_packed66_or_tweak_mul": bool(
                re.search(r"packed66|tweak_mul|SECP521R1_EC_PACKED", txt)
            ),
        }
    return {"libsecp521r1": lib_audit, "bitcoin_dev": node_audit}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--lib-dir", default=None)
    ap.add_argument("--node-dir", default=None)
    args = ap.parse_args()
    report = {
        "test_link_parity": verify_test_link_parity(),
        "exhaustive_small_order_groups": verify_exhaustive_groups(),
        "minimal_boundary_vectors": verify_minimal_boundary_vectors(),
    }
    if args.lib_dir and args.node_dir:
        report["source_census"] = audit_tree(args.lib_dir, args.node_dir)
    report["RESULT"] = "PASS"
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
