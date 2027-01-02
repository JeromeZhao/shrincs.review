"""Reproduces bip-0341.mediawiki L207-231 and L270-275 omitting the m <= 128 depth limit."""
import hashlib

P = 0xFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFEFFFFFC2F
SECP256K1_ORDER = 0xFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFEBAAEDCE6AF48A03BBFD25E8CD0364141
G = (0x79BE667EF9DCBBAC55A06295CE870B07029BFCDB2DCE28D959F2815B16F81798,
     0x483ADA7726A3C4655DA4FBFC0E1108A8FD17B448A68554199C47D08FFB10D4B8)

def bytes_from_int(x): return x.to_bytes(32, "big")
def int_from_bytes(b): return int.from_bytes(b, "big")
def x(pt): return pt[0]
def has_even_y(pt): return pt[1] % 2 == 0
def tagged_hash(tag, msg):
    th = hashlib.sha256(tag.encode()).digest()
    return hashlib.sha256(th + th + msg).digest()
def point_add(P1, P2):
    if P1 is None: return P2
    if P2 is None: return P1
    if P1[0] == P2[0] and P1[1] != P2[1]: return None
    if P1 == P2: lam = (3 * P1[0] * P1[0] * pow(2 * P1[1], P - 2, P)) % P
    else: lam = ((P2[1] - P1[1]) * pow(P2[0] - P1[0], P - 2, P)) % P
    x3 = (lam * lam - P1[0] - P2[0]) % P
    return (x3, (lam * (P1[0] - x3) - P1[1]) % P)
def point_mul(pt, n):
    R = None
    for i in range(n.bit_length()):
        if (n >> i) & 1: R = point_add(R, pt)
        pt = point_add(pt, pt)
    return R
def lift_x(bx):
    if bx >= P: return None
    y_sq = (pow(bx, 3, P) + 7) % P
    yv = pow(y_sq, (P + 1) // 4, P)
    if pow(yv, 2, P) != y_sq: return None
    return (bx, yv if yv % 2 == 0 else P - yv)
def ser_script(s):
    l = len(s)
    if l < 253: return bytes([l]) + s
    return b"\xfd" + l.to_bytes(2, "little") + s

# Verbatim from ext-waystone-pr2-waystone bip-0341.mediawiki L183-191, L207-231, L270-275
def taproot_tweak_pubkey(pubkey, h):
    t = int_from_bytes(tagged_hash("TapTweak", pubkey + h))
    if t >= SECP256K1_ORDER:
        raise ValueError
    P_pt = lift_x(int_from_bytes(pubkey))
    if P_pt is None:
        raise ValueError
    Q = point_add(P_pt, point_mul(G, t))
    return 0 if has_even_y(Q) else 1, bytes_from_int(x(Q))

def taproot_tree_helper(script_tree):
    if isinstance(script_tree, tuple):
        leaf_version, script = script_tree
        h = tagged_hash("TapLeaf", bytes([leaf_version]) + ser_script(script))
        return ([((leaf_version, script), bytes())], h)
    left, left_h = taproot_tree_helper(script_tree[0])
    right, right_h = taproot_tree_helper(script_tree[1])
    ret = [(l, c + right_h) for l, c in left] + [(l, c + left_h) for l, c in right]
    if right_h < left_h:
        left_h, right_h = right_h, left_h
    return (ret, tagged_hash("TapBranch", left_h + right_h))

def taproot_output_script(internal_pubkey, script_tree):
    if script_tree is None:
        h = bytes()
    else:
        _, h = taproot_tree_helper(script_tree)
    _, output_pubkey = taproot_tweak_pubkey(internal_pubkey, h)
    return bytes([0x51, 0x20]) + output_pubkey

def taproot_sign_script(internal_pubkey, script_tree, script_num, inputs):
    info, h = taproot_tree_helper(script_tree)
    (leaf_version, script), path = info[script_num]
    output_pubkey_y_parity, _ = taproot_tweak_pubkey(internal_pubkey, h)
    pubkey_data = bytes([output_pubkey_y_parity + leaf_version]) + internal_pubkey
    return inputs + [script, pubkey_data + path]

# Also verbatim validation check from bip-0341.mediawiki L68
def validate_control_len(c):
    return 33 <= len(c) <= 33 + 32 * 128 and (len(c) - 33) % 32 == 0

internal_pk = bytes_from_int(G[0])

for depth in (128, 129):
    tree = (0xc0, b"\x51")
    for _ in range(depth):
        tree = [tree, (0xc0, b"\x51")]
    spk = taproot_output_script(internal_pk, tree)
    wit = taproot_sign_script(internal_pk, tree, 0, [])
    cb = wit[-1]
    m = (len(cb) - 33) // 32
    print(f"depth={depth} spk_len={len(spk)} spk={spk.hex()} cb_len={len(cb)} m={m} valid_bip341_l68={validate_control_len(cb)}")
