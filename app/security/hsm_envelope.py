import boto3, base64, json, secrets
from cryptography.hazmat.primitives.ciphers.aead import AESGCM

class HSMEnvelopeEncryption:
    def __init__(self):
        self.kms = boto3.client('kms', region_name='us-gov-west-1')
        
    def encrypt_gradient(self, data: dict, user_id: str) -> dict:
        dek = AESGCM.generate_key(bit_length=256)
        nonce = secrets.token_bytes(12)
        ct = AESGCM(dek).encrypt(nonce, json.dumps(data).encode(), user_id.encode())
        
        kms_res = self.kms.encrypt(KeyId='alias/fl-gradient-key', Plaintext=dek, EncryptionContext={'UserId': user_id})
        return {'enc_dek': base64.b64encode(kms_res['CiphertextBlob']).decode(), 'nonce': base64.b64encode(nonce).decode(), 'ct': base64.b64encode(ct).decode()}
