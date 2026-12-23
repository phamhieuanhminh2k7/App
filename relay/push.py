# Web push: one notification to one phone (RFC 8291 for the locked content, RFC 8292 "VAPID" for who sends it).
# NOT RUN: it needs the package "cryptography" (pip install cryptography), which is not installed on this PC. Without it the relay carries requests all the
# same and answers /relay/push with one plain sentence. tools/test_relay.py runs the example of RFC 8291 through lock() as soon as the package is there.
import os, json, time, base64, urllib.request, urllib.error
from urllib.parse import urlparse
try:
    from cryptography.hazmat.primitives import hashes, serialization as S
    from cryptography.hazmat.primitives.asymmetric import ec, utils
    from cryptography.hazmat.primitives.ciphers.aead import AESGCM
    from cryptography.hazmat.primitives.kdf.hkdf import HKDF
except ImportError: ec = None
SERVICES = ("fcm.googleapis.com", "updates.push.services.mozilla.com", ".push.apple.com", ".notify.windows.com")      # nothing is ever sent anywhere else
b64 = lambda b: base64.urlsafe_b64encode(b).rstrip(b"=").decode()
def un64(s): return base64.urlsafe_b64decode(s + "=" * (-len(s) % 4))
def known(url): u = urlparse(str(url)); h = u.hostname or ""; return u.scheme == "https" and u.port in (None, 443) and any(h == s or s[0] == "." and h.endswith(s) for s in SERVICES)

def lock(text, p256dh, auth, mine=None, salt=None):
    """the content, locked for the one phone that holds the other half of the key"""
    mine = mine or ec.generate_private_key(ec.SECP256R1()); salt = salt or os.urandom(16); theirs = ec.EllipticCurvePublicKey.from_encoded_point(ec.SECP256R1(), un64(p256dh)); pub = point(mine)
    hk = lambda s, key, info, n: HKDF(algorithm=hashes.SHA256(), length=n, salt=s, info=info).derive(key)
    k = hk(un64(auth), mine.exchange(ec.ECDH(), theirs), b"WebPush: info\0" + un64(p256dh) + pub, 32)
    return salt + (4096).to_bytes(4, "big") + bytes([len(pub)]) + pub + AESGCM(hk(salt, k, b"Content-Encoding: aes128gcm\0", 16)).encrypt(hk(salt, k, b"Content-Encoding: nonce\0", 12), text + b"\x02", None)
def point(k): return k.public_key().public_bytes(S.Encoding.X962, S.PublicFormat.UncompressedPoint)

class Still(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *a): return None                               # a push service does not send us on
class Push:
    def __init__(self, home, contact):
        self.contact, self.key, self.problem = contact, "", ""
        if not ec: self.problem = "The relay cannot send notifications yet: the Python package cryptography is not installed there."; return
        f = os.path.join(home, "vapid.pem")                                   # keep this file: with another key every phone has to say yes again
        if not os.path.isfile(f):
            with open(os.open(f, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600), "wb") as h: h.write(ec.generate_private_key(ec.SECP256R1()).private_bytes(S.Encoding.PEM, S.PrivateFormat.PKCS8, S.NoEncryption()))
        with open(f, "rb") as h: self.own = S.load_pem_private_key(h.read(), None)
        self.key = b64(point(self.own))
    def pass_for(self, url):
        u = urlparse(url); x = b64(json.dumps({"typ": "JWT", "alg": "ES256"}).encode()) + "." + b64(json.dumps({"aud": f"https://{u.netloc}", "exp": int(time.time()) + 12 * 3600, "sub": self.contact}).encode())
        r, s = utils.decode_dss_signature(self.own.sign(x.encode(), ec.ECDSA(hashes.SHA256()))); return x + "." + b64(r.to_bytes(32, "big") + s.to_bytes(32, "big"))
    def send(self, sub, words):
        """-> "sent", "gone" (this phone does not want it any more) or what went wrong"""
        try:
            url = sub["endpoint"]
            if not known(url): return "not a push service"
            q = urllib.request.Request(url, lock(json.dumps(words, ensure_ascii=False).encode(), sub["keys"]["p256dh"], sub["keys"]["auth"]), {"Content-Type": "application/octet-stream", "Content-Encoding": "aes128gcm", "TTL": "86400", "Urgency": "high", "Authorization": f"vapid t={self.pass_for(url)}, k={self.key}"}, method="POST")
            with urllib.request.build_opener(Still).open(q, timeout=15): return "sent"
        except urllib.error.HTTPError as e: return "gone" if e.code in (404, 410) else f"the push service answered {e.code}"
        except Exception as e: return f"not sent ({type(e).__name__})"
