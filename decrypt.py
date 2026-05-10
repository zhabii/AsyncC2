import pathlib
from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric import padding
from cryptography.hazmat.primitives import hashes
from cryptography.fernet import Fernet

BASE_DIR = pathlib.Path(__file__).resolve().parent
PRIVATE_KEY_PATH = "crypto/server.key"
ENCRYPTED_KEY_PATH = "crypto/test_dir/encrypted_symmetric.bin"
TARGET_FILE = "crypto/test_dir/data.txt.encrypted"


def main():
    with open(PRIVATE_KEY_PATH, "rb") as f:
        private_key = serialization.load_pem_private_key(f.read(), password=None)

    with open(ENCRYPTED_KEY_PATH, "rb") as f:
        encrypted_sym = f.read()
        symmetric_key = private_key.decrypt(
            encrypted_sym,
            padding.OAEP(
                mgf=padding.MGF1(algorithm=hashes.SHA256()),
                algorithm=hashes.SHA256(),
                label=None,
            ),
        )

    print(f"Symmetric key: {symmetric_key.hex()}")
    with open("symmetric_key.bin", "wb") as f:
        f.write(symmetric_key)

    fernet = Fernet(symmetric_key)
    with open(TARGET_FILE, "rb") as f:
        encrypted_data = f.read()
        decrypted_data = fernet.decrypt(encrypted_data)

    with open(TARGET_FILE + ".decrypted", "wb") as f:
        f.write(decrypted_data)

    print(f"Decrypted: {TARGET_FILE}.decrypted")


if __name__ == "__main__":
    main()
