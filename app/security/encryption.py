from cryptography.hazmat.primitives.ciphers.aead import AESGCM, ChaCha20Poly1305
from cryptography.hazmat.primitives.asymmetric import x25519
from cryptography.hazmat.primitives.kdf.hkdf import HKDF
from cryptography.hazmat.primitives import hashes, serialization

class UnifiedEncryptionService:
    def encrypt(self, plaintext: str, peer_pub_hex: str, user_agent: str) -> dict:
        peer_pub = x25519.X25519PublicKey.from_public_bytes(bytes.fromhex(peer_pub_hex))
        eph_priv = x25519.X25519PrivateKey.generate()
        shared = eph_priv.exchange(peer_pub)
        
        ua = user_agent.lower()
        if 'iphone' in ua or 'mac' in ua: # Apple Standard
            hkdf = HKDF(hashes.SHA256(), 60, b'FL_2024', b'enc')
            km = hkdf.derive(shared)
            ct = AESGCM(km[:32]).encrypt(km[32:44], plaintext.encode(), b'FL')
            return {'std': 'Apple', 'eph': eph_priv.public_key().public_bytes(serialization.Encoding.Raw, serialization.PublicFormat.Raw).hex(), 'iv': km[32:44].hex(), 'ct': ct.hex()}
        else: # Google/ChaCha20 Standard
            hkdf = HKDF(hashes.SHA512(), 44, b'google_hpke', b'ChaCha20')
            km = hkdf.derive(shared)
            ct = ChaCha20Poly1305(km[:32]).encrypt(km[32:44], plaintext.encode(), b'FL')
            return {'std': 'Google', 'eph': eph_priv.public_key().public_bytes(serialization.Encoding.Raw, serialization.PublicFormat.Raw).hex(), 'nonce': km[32:44].hex(), 'ct': ct.hex()}
