#!/usr/bin/env python3
"""Own standard-library, bounded Family-B same-message WOTS disclosure lab.

The public PASS vector contains its test secret seed. It is used *only* to make
the second valid signature; the third signature uses only the two WOTS bodies.
"""
import vector0 as v

sk_seed = bytes.fromhex(v.fields['sk'])[:v.N]
assert sk_seed == bytes.fromhex(v.fields['seed'])[:v.N]
first_wots = v.first[:v.R + 4 + v.L*v.N]


def digits_for(root, counter):
    d = list(v.h(v.adrs(14, v.tree_index, v.leaf_index) + root + counter.to_bytes(4, 'big')))
    return d if sum(d) == 2040 else None


def sign_wots(root, counter, digits):
    result = bytearray(first_wots[:v.R] + counter.to_bytes(4, 'big'))
    for chain, nsteps in enumerate(digits):
        value = v.h(v.adrs(16, v.tree_index, v.leaf_index, chain) + sk_seed)
        for step in range(nsteps):
            value = v.h(v.adrs(11, v.tree_index, v.leaf_index, chain, step) + value)
        result.extend(value)
    return bytes(result)


first_digits = digits_for(v.root_j, v.first_counter)
assert first_digits == v.first_digits
assert sign_wots(v.root_j, v.first_counter, first_digits)[v.R+4:] == first_wots[v.R+4:]
print('Own seed-derived WOTS chain points reproduce PASS signature 0:', True, flush=True)


def modified_pors_root(which_byte):
    changed = bytearray(v.sig[v.N:v.N+v.R+(v.K+v.M_MAX)*v.N])
    changed[v.R] ^= which_byte
    v.pors_sig = bytes(changed)
    root, used = v.pors_root(v.bottom_index)
    assert used == v.used_j
    return bytes(changed), root


best = None
for change in range(1, 256):
    body, root = modified_pors_root(change)
    for counter in range(2000):
        digits = digits_for(root, counter)
        if digits is not None:
            break
    else:
        continue
    lower = [min(x, y) for x, y in zip(first_digits, digits)]
    score = sum(lower)
    if best is None or score < best[0]:
        best = score, change, body, root, counter, digits, lower

assert best is not None
score, change2, pors2, root2, counter2, digits2, lower = best
second_wots = sign_wots(root2, counter2, digits2)
second = v.sig[:v.N] + pors2 + second_wots + v.first[v.R+4+v.L*v.N:] + v.second
assert len(second) == len(v.sig)
lower_root, got_digits, _ = v.verify_xmss_internal(root2, second[v.N+len(pors2):v.N+len(pors2)+v.xmss_length], 0, v.tree_index, v.leaf_index)
assert lower_root == v.lower and got_digits == digits2
second_upper, _, _ = v.verify_xmss_internal(lower_root, second[-v.xmss_length:], 1, 0, v.tree_index)
assert v.h(v.adrs(17) + v.sf + second_upper) == v.pk_root
print('Second valid signature, changed PORS body and own WOTS signing:', True, flush=True)
print('Second PORS root:', root2.hex(), 'counter:', counter2, 'min digit sum:', score, flush=True)
del sk_seed


def forge_wots(root, counter, target_digits):
    forged = bytearray(first_wots[:v.R] + counter.to_bytes(4, 'big'))
    for chain, target in enumerate(target_digits):
        a, b = first_digits[chain], digits2[chain]
        if a <= b:
            value = first_wots[v.R+4+chain*v.N:v.R+4+(chain+1)*v.N]
            start = a
        else:
            value = second_wots[v.R+4+chain*v.N:v.R+4+(chain+1)*v.N]
            start = b
        for step in range(start, target):
            value = v.h(v.adrs(11, v.tree_index, v.leaf_index, chain, step) + value)
        forged.extend(value)
    return bytes(forged)


change3 = next(x for x in range(1, 256) if x != change2)
pors3, root3 = modified_pors_root(change3)
max_trials = 10_000_000
for ctr in range(max_trials):
    target = digits_for(root3, ctr)
    if target is not None and all(x <= y for x, y in zip(lower, target)):
        break
else:
    raise RuntimeError(f'No compatible counter in {max_trials} trials; bounded demo inconclusive')
forged_wots = forge_wots(root3, ctr, target)
third = v.sig[:v.N] + pors3 + forged_wots + v.first[v.R+4+v.L*v.N:] + v.second
assert len(third) == len(v.sig)
v.pors_sig = third[v.N:v.N+len(pors3)]
root3_from_signature, _ = v.pors_root(v.bottom_index)
assert root3_from_signature == root3
third_first = third[v.N+len(pors3):v.N+len(pors3)+v.xmss_length]
root3_recovered, got_target, _ = v.verify_xmss_internal(root3_from_signature, third_first, 0, v.tree_index, v.leaf_index)
assert root3_recovered == v.lower and got_target == target
third_upper, _, _ = v.verify_xmss_internal(root3_recovered, third[-v.xmss_length:], 1, 0, v.tree_index)
final = v.h(v.adrs(17) + v.sf + third_upper)
assert final == v.pk_root
assert third != v.sig and third != second
print('Third signature assembled without secret seed:', True, flush=True)
print('Third PORS root:', root3.hex(), 'counter:', ctr, 'target digits:', bytes(target).hex(), flush=True)
print('Third lower XMSS root:', root3_recovered.hex(), 'final PK root matches:', final == v.pk_root, flush=True)
print('All three use the original R/message. This lab validates chain reuse and verifier acceptance, but is NOT an EUF-CMA fresh-message forgery.', flush=True)
