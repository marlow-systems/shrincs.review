#!/usr/bin/env python3
"""Independent SHA-256/ADRS reconstruction for public Family-B PASS vector 0.

Input: local copy of tests/SHRINCS-B_pass.rsp from PIN-R1-famB-rs.
Check its Git blob ID is 080717a4ad7c960522bca7a2bd3a11490f4ebeaa
before using it. Run only in the review project's isolated runner.
"""
import hashlib
import sys
from pathlib import Path

N, R, K, T, B = 16, 32, 6, 9245141, 24
HSL, D, M_MAX = 24, 2, 91
L = 16
H_PRIME = HSL // D
C = 256 // B
XOF_OFFSET_BITS = (((1 << B) * K + T - 1) // T + 7) * B + 16
XOF_BLOCK_IDX = (XOF_OFFSET_BITS + 32 + 255) >> 8

if len(sys.argv) != 2:
    raise SystemExit('usage: python3 vector0.py path/to/SHRINCS-B_pass.rsp')

record = next(
    block for block in Path(sys.argv[1]).read_text().split('\n\n')
    if 'count  = 0' in block
)
fields = {}
for line in record.splitlines():
    if '=' in line:
        key, value = line.split('=', 1)
        fields[key.strip()] = value.strip()
msg, pk, sig = (bytes.fromhex(fields[k]) for k in ('msg', 'pk', 'sig'))
assert len(msg) == 33 and len(pk) == 32 and len(sig) == 2568
pk_seed, pk_root = pk[:N], pk[N:]
sf, pors_sig = sig[:N], sig[N:N + R + (K + M_MAX) * N]
randomizer = pors_sig[:R]
base = pk_seed + bytes(48)


def adrs(type_code, tree=0, keypair=0, height=0, index=0, layer=0):
    x = bytearray(32)
    x[0:4] = layer.to_bytes(4, 'big')
    x[8:16] = tree.to_bytes(8, 'big')
    x[16:20] = type_code.to_bytes(4, 'big')
    x[20:24] = keypair.to_bytes(4, 'big')
    x[24:28] = height.to_bytes(4, 'big')
    x[28:32] = index.to_bytes(4, 'big')
    return bytes(x)


def h(data, full=False):
    out = hashlib.sha256(base + data).digest()
    return out if full else out[:N]


def extract_bits(src, start, n):
    value = 0
    for bit in range(start, start + n):
        value = (value << 1) | ((src[bit // 8] >> (7 - bit % 8)) & 1)
    return value


digest = h(adrs(0x0f) + randomizer + pk_root + msg, True)
blocks, indices = [], []
for i in range(10):
    block = h(adrs(0x0a) + digest + i.to_bytes(4, 'big'), True)
    if i < XOF_BLOCK_IDX:
        blocks.append(block)
    for slot in range(C):
        if len(indices) == K:
            break
        candidate = extract_bits(block, slot * B, B)
        if candidate < T and candidate not in indices:
            indices.append(candidate)
    if i >= XOF_BLOCK_IDX and len(indices) == K:
        break
indices.sort()
stream = b''.join(blocks)
bottom_index = extract_bits(stream, XOF_OFFSET_BITS, HSL)
tree_index, leaf_index = bottom_index >> H_PRIME, bottom_index & ((1 << H_PRIME) - 1)


def pors_root(tree):
    offset = R
    s = T - (1 << (B - 1))
    active, pending = [], []
    for idx in indices:
        secret = pors_sig[offset:offset + N]
        offset += N
        node = h(adrs(0x06, tree, 0, 0, idx) + secret)
        if idx < 2 * s:
            active.append((0, idx, node))
        else:
            pending.append((1, idx - s, node))
    for level in range(B):
        paired = [False] * len(active)
        for j in range(len(active) - 1):
            if active[j+1][1] == (active[j][1] ^ 1):
                paired[j] = paired[j+1] = True
        next_active = []
        for j, (_, idx, node) in enumerate(active):
            if paired[j] and idx % 2 == 0:
                continue
            address = adrs(0x07, tree, 0, level + 1, idx >> 1)
            if paired[j]:
                left, right = active[j-1][2], node
            else:
                sibling = pors_sig[offset:offset + N]
                assert len(sibling) == N
                offset += N
                left, right = (node, sibling) if idx % 2 == 0 else (sibling, node)
            next_active.append((level+1, idx >> 1, h(address + left + right)))
        active = next_active + pending
        pending = []
        if len(active) == 1 and active[0][1] == 0:
            break
    root = h(adrs(0x08, tree) + active[0][2])
    return root, (offset - R - K * N) // N


root_0, used_0 = pors_root(0)
root_j, used_j = pors_root(bottom_index)
assert used_0 == used_j
assert pors_sig[R + K*N + used_j*N:] == bytes((M_MAX-used_j)*N)
print('R:', randomizer.hex())
print('digest:', digest.hex())
print('xof_offset_bits:', XOF_OFFSET_BITS, 'xof_block_idx:', XOF_BLOCK_IDX)
print('PORS indices:', indices)
print('bottom tree, leaf, J:', tree_index, leaf_index, bottom_index)
print('octopus used nodes:', used_j)
print('PORS root at tree 0:', root_0.hex())
print('PORS root at tree J:', root_j.hex())
print('roots differ:', root_0 != root_j)


def verify_xmss_internal(message, xmss_signature, layer, tree, leaf):
    wots_length = R + 4 + L * N
    wots = xmss_signature[:wots_length]
    auth = xmss_signature[wots_length:]
    assert len(wots) == wots_length and len(auth) == H_PRIME * N
    counter = int.from_bytes(wots[R:R+4], 'big')
    digits = list(h(adrs(0x0e, tree, leaf, layer=layer) + message + counter.to_bytes(4, 'big')))
    assert sum(digits) == 2040
    endpoints = []
    for chain_index, start in enumerate(digits):
        value = wots[R+4+chain_index*N:R+4+(chain_index+1)*N]
        for step in range(start, 255):
            value = h(adrs(0x0b, tree, leaf, chain_index, step, layer) + value)
        endpoints.append(value)
    node = h(adrs(0x0c, tree, leaf, layer=layer) + b''.join(endpoints))
    idx = leaf
    for height in range(H_PRIME):
        sibling = auth[height*N:(height+1)*N]
        left, right = (node, sibling) if idx % 2 == 0 else (sibling, node)
        node = h(adrs(0x0d, tree, 0, height+1, idx >> 1, layer) + left + right)
        idx >>= 1
    return node, digits, counter


offset = N + R + (K + M_MAX) * N
xmss_length = R + 4 + L*N + H_PRIME*N
first = sig[offset:offset+xmss_length]
second = sig[offset+xmss_length:offset+2*xmss_length]
assert len(first) == len(second) == xmss_length
lower, first_digits, first_counter = verify_xmss_internal(root_j, first, 0, tree_index, leaf_index)
upper, second_digits, second_counter = verify_xmss_internal(lower, second, 1, 0, tree_index)
final_root = h(adrs(0x11) + sf + upper)
assert final_root == pk_root
print('bottom WOTS ctr, digit sum:', first_counter, sum(first_digits))
print('bottom WOTS signed message:', root_j.hex())
print('lower XMSS root:', lower.hex())
print('upper XMSS root:', upper.hex())
print('final public root matches PASS vector:', final_root == pk_root)
