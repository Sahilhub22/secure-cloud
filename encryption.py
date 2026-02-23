from cryptography.fernet import Fernet
import os

# Load key
def load_key():
    return open("secret.key", "rb").read()


# Encrypt file
def encrypt_file(filepath):

    key = load_key()
    fernet = Fernet(key)

    with open(filepath, "rb") as file:
        original = file.read()

    encrypted = fernet.encrypt(original)

    filename = os.path.basename(filepath)
    encrypted_path = os.path.join("storage", filename + ".enc")

    with open(encrypted_path, "wb") as file:
        file.write(encrypted)

    return encrypted_path


# Decrypt file
def decrypt_file(filepath):

    key = load_key()
    fernet = Fernet(key)

    with open(filepath, "rb") as file:
        encrypted = file.read()

    decrypted = fernet.decrypt(encrypted)

    filename = os.path.basename(filepath).replace(".enc", "")
    decrypted_path = os.path.join("storage", filename)

    with open(decrypted_path, "wb") as file:
        file.write(decrypted)

    return decrypted_path