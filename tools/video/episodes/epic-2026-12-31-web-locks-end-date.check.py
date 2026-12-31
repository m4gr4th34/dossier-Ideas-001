# Epic result of the day, 31 Dec 2026: a check on what the US deadline change touches.
# WRITTEN BEFORE THE RUN (31 Dec 2026, 07:36 PT). One run.
# On 30 Dec 2026 NIST deprecated elliptic curves under 384 bits (P-256, Ed25519 and others) and set the end of new use at
# 31 Dec 2027; RSA and the larger curves are deprecated after 2028 and planned to be disallowed after 2032.
# Question: of the root certificates THIS machine trusts (the list every secure web connection is checked against), how many
# use a key of each kind? Data: /etc/ssl/certs/ca-certificates.crt (the operating system's copy of the public root list,
# package version printed below). Each root's public key type is read with a standard parser. Nothing is fetched.
# Guesses, each with a probability, written first:
#   G1 (80%): at least 60 percent of the roots use RSA.
#   G2 (70%): of the elliptic-curve roots, more than half are on P-384.
#   G3 (75%): roots on P-256 are fewer than 10 percent of all roots.
#   G4 (85%): at least one root is on P-256.
#   G5 (60%): no root uses Ed25519 or a post-quantum signature key.
# What it cannot show: roots are the top of the chain only. The certificates websites present, the keys in phones' passkeys
# and the key exchange in each connection are where P-256 and its relatives are most used, and none of those are counted here.
# This is one machine's list (a Linux server image), not a phone's or a browser's.
import subprocess, collections
from cryptography import x509
from cryptography.hazmat.primitives.asymmetric import rsa, ec, ed25519, ed448, dsa
pem = open('/etc/ssl/certs/ca-certificates.crt', 'rb').read()
certs = x509.load_pem_x509_certificates(pem)
kinds = collections.Counter(); rsa_bits = collections.Counter(); other = []
for c in certs:
    k = c.public_key()
    if isinstance(k, rsa.RSAPublicKey): kinds['RSA'] += 1; rsa_bits[k.key_size] += 1
    elif isinstance(k, ec.EllipticCurvePublicKey): kinds['EC ' + k.curve.name] += 1
    elif isinstance(k, ed25519.Ed25519PublicKey): kinds['Ed25519'] += 1
    elif isinstance(k, ed448.Ed448PublicKey): kinds['Ed448'] += 1
    elif isinstance(k, dsa.DSAPublicKey): kinds['DSA'] += 1
    else: kinds['other'] += 1; other.append(type(k).__name__)
n = len(certs)
print('root list package:', subprocess.run(['dpkg-query', '-W', '-f', '${Version}', 'ca-certificates'], capture_output=True, text=True).stdout or 'unknown')
print('roots on this machine:', n)
for k, v in kinds.most_common(): print('  %-16s %3d  (%.1f percent)' % (k, v, 100.0 * v / n))
print('  RSA key sizes:', dict(sorted(rsa_bits.items())))
if other: print('  other key types:', collections.Counter(other))
ecn = sum(v for k, v in kinds.items() if k.startswith('EC ')); p256 = kinds.get('EC secp256r1', 0); p384 = kinds.get('EC secp384r1', 0)
print('G1 at least 60 percent RSA: %s (%.1f percent)' % ('MET' if kinds['RSA'] >= 0.6 * n else 'NOT MET', 100.0 * kinds['RSA'] / n))
print('G2 more than half of the elliptic-curve roots on P-384: %s (%d of %d)' % ('MET' if 2 * p384 > ecn else 'NOT MET', p384, ecn))
print('G3 P-256 roots fewer than 10 percent of all: %s (%d of %d, %.1f percent)' % ('MET' if p256 < 0.1 * n else 'NOT MET', p256, n, 100.0 * p256 / n))
print('G4 at least one root on P-256: %s (%d)' % ('MET' if p256 >= 1 else 'NOT MET', p256))
pq = kinds.get('other', 0); ed = kinds.get('Ed25519', 0)
print('G5 no root on Ed25519 or a post-quantum key: %s (Ed25519 %d, other key types %d)' % ('MET' if pq == 0 and ed == 0 else 'NOT MET', ed, pq))
small = sum(v for k, v in kinds.items() if k in ('EC secp256r1', 'EC secp224r1', 'Ed25519'))
later = n - small - kinds.get('other', 0)
print('On the list for the end of 2027 (curves under 384 bits): %d of %d roots. On the list for 2028 and 2032 (RSA and larger curves): %d. On neither list: %d.' % (small, n, later, kinds.get('other', 0)))
