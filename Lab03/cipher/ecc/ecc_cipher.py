from cryptography.hazmat.primitives.asymmetric.ec import (
    generate_private_key, SECP256R1, ECDH
)
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import ec
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
from cryptography.hazmat.primitives import padding as sym_padding
import os, json, base64

KEY_DIR = 'cipher/ecc/keys'

class ECCCipher:
    def __init__(self):
        if not os.path.exists(KEY_DIR):
            os.makedirs(KEY_DIR)

    def generate_keys(self):
        private_key = generate_private_key(SECP256R1())
        public_key = private_key.public_key()
        with open(f'{KEY_DIR}/privateKey.pem', 'wb') as f:
            f.write(private_key.private_bytes(
                serialization.Encoding.PEM,
                serialization.PrivateFormat.PKCS8,
                serialization.NoEncryption()
            ))
        with open(f'{KEY_DIR}/publicKey.pem', 'wb') as f:
            f.write(public_key.public_bytes(
                serialization.Encoding.PEM,
                serialization.PublicFormat.SubjectPublicKeyInfo
            ))

    def load_keys(self):
        with open(f'{KEY_DIR}/privateKey.pem', 'rb') as f:
            private_key = serialization.load_pem_private_key(f.read(), password=None)
        with open(f'{KEY_DIR}/publicKey.pem', 'rb') as f:
            public_key = serialization.load_pem_public_key(f.read())
        return private_key, public_key

    def encrypt(self, message):
        private_key, public_key = self.load_keys()
        ephemeral_key = generate_private_key(SECP256R1())
        shared_key = ephemeral_key.exchange(ECDH(), public_key)
        aes_key = shared_key[:16]
        iv = os.urandom(16)
        padder = sym_padding.PKCS7(128).padder()
        padded = padder.update(message.encode()) + padder.finalize()
        cipher = Cipher(algorithms.AES(aes_key), modes.CBC(iv))
        encryptor = cipher.encryptor()
        ciphertext = encryptor.update(padded) + encryptor.finalize()
        ephemeral_pub = ephemeral_key.public_key().public_bytes(
            serialization.Encoding.PEM,
            serialization.PublicFormat.SubjectPublicKeyInfo
        )
        result = {
            'ephemeral_pub': base64.b64encode(ephemeral_pub).decode(),
            'iv': base64.b64encode(iv).decode(),
            'ciphertext': base64.b64encode(ciphertext).decode()
        }
        return json.dumps(result)

    def decrypt(self, encrypted_json):
        private_key, _ = self.load_keys()
        data = json.loads(encrypted_json)
        ephemeral_pub_bytes = base64.b64decode(data['ephemeral_pub'])
        iv = base64.b64decode(data['iv'])
        ciphertext = base64.b64decode(data['ciphertext'])
        ephemeral_pub = serialization.load_pem_public_key(ephemeral_pub_bytes)
        shared_key = private_key.exchange(ECDH(), ephemeral_pub)
        aes_key = shared_key[:16]
        cipher = Cipher(algorithms.AES(aes_key), modes.CBC(iv))
        decryptor = cipher.decryptor()
        padded = decryptor.update(ciphertext) + decryptor.finalize()
        unpadder = sym_padding.PKCS7(128).unpadder()
        return (unpadder.update(padded) + unpadder.finalize()).decode()