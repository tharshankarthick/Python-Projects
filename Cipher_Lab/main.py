import base64
import hashlib
import hmac
import json
import os
import sys

from PyQt6.QtCore import Qt
from PyQt6.QtGui import QFont
from PyQt6.QtWidgets import (
    QApplication,
    QComboBox,
    QFileDialog,
    QFormLayout,
    QFrame,
    QGridLayout,
    QHBoxLayout,
    QHeaderView,
    QLabel,
    QLineEdit,
    QListWidget,
    QMainWindow,
    QMessageBox,
    QPushButton,
    QScrollArea,
    QSpinBox,
    QStackedWidget,
    QTableWidget,
    QTableWidgetItem,
    QTextEdit,
    QVBoxLayout,
    QWidget,
)

try:
    import mysql.connector
    from mysql.connector import Error as MySQLError
    MYSQL_AVAILABLE = True
except ImportError:
    mysql = None
    MySQLError = Exception
    MYSQL_AVAILABLE = False

try:
    from cryptography.exceptions import InvalidSignature, InvalidTag
    from cryptography.hazmat.primitives import hashes, serialization
    from cryptography.hazmat.primitives.asymmetric import padding, rsa
    from cryptography.hazmat.primitives.ciphers.aead import AESGCM
    CRYPTO_AVAILABLE = True
except ImportError:
    InvalidSignature = Exception
    InvalidTag = Exception
    hashes = None
    serialization = None
    padding = None
    rsa = None
    AESGCM = None
    CRYPTO_AVAILABLE = False


APP_NAME = "CipherLab"
APP_TAGLINE = "Learn, Test, and Explore Cryptography Safely"
CONFIG_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "db_config.json")
CLAB_MAGIC = b"CLAB"      
CLAB_VERSION = b"\x01"    
NONCE_SIZE = 12           

DARK_STYLE = """
QMainWindow, QWidget {
    background-color: #0d1117;
    color: #e6edf3;
    font-family: "Segoe UI", Arial, sans-serif;
    font-size: 13px;
}
#Sidebar {
    background-color: #111827;
    border-right: 1px solid #1f2937;
}
#AppTitle {
    color: #22d3ee;
    font-size: 20px;
    font-weight: bold;
}
#AppSubtitle {
    color: #9ca3af;
    font-size: 11px;
}
QPushButton#NavButton {
    background-color: transparent;
    color: #cbd5e1;
    text-align: left;
    padding: 10px 14px;
    border: none;
    border-radius: 6px;
    font-size: 13px;
}
QPushButton#NavButton:hover {
    background-color: #1e293b;
    color: #22d3ee;
}
QPushButton#NavButton[active="true"] {
    background-color: #164e63;
    color: #67e8f9;
    font-weight: bold;
}
QFrame#Card {
    background-color: #161b22;
    border: 1px solid #263041;
    border-radius: 10px;
    padding: 14px;
}
QLabel#PageTitle {
    color: #f8fafc;
    font-size: 22px;
    font-weight: bold;
}
QLabel#SectionTitle {
    color: #22d3ee;
    font-size: 15px;
    font-weight: bold;
}
QLabel#StatValue {
    color: #22d3ee;
    font-size: 28px;
    font-weight: bold;
}
QLabel#StatLabel {
    color: #94a3b8;
    font-size: 12px;
}
QLabel#WarningBanner {
    background-color: #3f2d0d;
    color: #fcd34d;
    border: 1px solid #92400e;
    border-radius: 6px;
    padding: 8px 12px;
}
QLabel#InfoBanner {
    background-color: #0c2d3d;
    color: #67e8f9;
    border: 1px solid #155e75;
    border-radius: 6px;
    padding: 8px 12px;
}
QLineEdit, QTextEdit, QSpinBox, QComboBox {
    background-color: #0b1220;
    color: #f1f5f9;
    border: 1px solid #334155;
    border-radius: 6px;
    padding: 7px 10px;
}
QLineEdit:focus, QTextEdit:focus, QSpinBox:focus, QComboBox:focus {
    border: 1px solid #22d3ee;
}
QPushButton#PrimaryButton {
    background-color: #0891b2;
    color: #ffffff;
    border: none;
    border-radius: 6px;
    padding: 8px 16px;
    font-weight: bold;
}
QPushButton#PrimaryButton:hover {
    background-color: #06b6d4;
}
QPushButton#SecondaryButton {
    background-color: #1e293b;
    color: #e2e8f0;
    border: 1px solid #334155;
    border-radius: 6px;
    padding: 8px 14px;
}
QPushButton#SecondaryButton:hover {
    border-color: #22d3ee;
    color: #22d3ee;
}
QPushButton#SuccessButton {
    background-color: #059669;
    color: #ffffff;
    border: none;
    border-radius: 6px;
    padding: 8px 16px;
    font-weight: bold;
}
QPushButton#SuccessButton:hover {
    background-color: #10b981;
}
QTableWidget {
    background-color: #0b1220;
    alternate-background-color: #111a2c;
    color: #e2e8f0;
    border: 1px solid #263041;
    border-radius: 6px;
    gridline-color: #1e293b;
}
QHeaderView::section {
    background-color: #161b22;
    color: #22d3ee;
    padding: 8px;
    border: 1px solid #263041;
    font-weight: bold;
}
QListWidget {
    background-color: #0b1220;
    color: #e2e8f0;
    border: 1px solid #263041;
    border-radius: 6px;
    padding: 4px;
}
QListWidget::item {
    padding: 8px;
    border-radius: 4px;
}
QListWidget::item:selected {
    background-color: #164e63;
    color: #67e8f9;
}
"""

LEARNING_TOPICS = [
    {
        "title": "What is Cryptography?",
        "explanation": "Cryptography is the science of protecting information so only authorized people can read or verify it.",
        "how_it_works": "It uses mathematical rules (algorithms) and secret values (keys) to transform readable data into unreadable data and back again.",
        "use_case": "Protecting passwords, HTTPS websites, banking apps, and private messaging (like Signal or WhatsApp).",
        "example": "Turning 'HELLO' into unreadable ciphertext before sending it over the internet.",
        "limitations": "Strong cryptography still fails if users choose weak passwords or share their secret keys carelessly."
    },
    {
        "title": "Encryption vs Decryption",
        "explanation": "Encryption scrambles readable plaintext into ciphertext. Decryption turns ciphertext back into readable plaintext.",
        "how_it_works": "Encryption takes (plaintext + key) and outputs ciphertext. Decryption takes (ciphertext + key) and restores the original plaintext.",
        "use_case": "Encrypting files before uploading them to cloud storage, then decrypting them when you download them.",
        "example": "Caesar cipher with shift 3 turns 'CAT' into 'FDW' (encrypt) and 'FDW' back into 'CAT' (decrypt).",
        "limitations": "If you lose the decryption key for modern encryption, the data cannot be recovered."
    },
    {
        "title": "Classical vs Modern Cryptography",
        "explanation": "Classical cryptography rearranges or substitutes letters by hand. Modern cryptography uses advanced math on binary bits (0s and 1s).",
        "how_it_works": "Classical ciphers rely on small key spaces and simple letter patterns. Modern ciphers like AES and RSA rely on hard mathematical problems.",
        "use_case": "Classical ciphers are taught for history and learning. Modern cryptography secures the entire modern internet.",
        "example": "Caesar Cipher (classical) vs AES-256-GCM (modern).",
        "limitations": "Classical ciphers can be broken in milliseconds by a computer and must never protect real data."
    },
    {
        "title": "Caesar Cipher",
        "explanation": "One of the oldest ciphers, named after Julius Caesar. It shifts every letter in the alphabet by a fixed number.",
        "how_it_works": "For each letter A-Z, move forward by the shift value (wrapping around from Z to A). Spaces and punctuation stay unchanged.",
        "use_case": "Classroom exercises and simple puzzles.",
        "example": "Shift 3: 'HELLO' -> 'KHOOR'. Shift -3 reverses it back to 'HELLO'.",
        "limitations": "There are only 25 possible shifts, so anyone can try all of them in seconds (brute force)."
    },
    {
        "title": "Vigenère Cipher",
        "explanation": "A stronger classical cipher that uses a keyword instead of a single shift number.",
        "how_it_works": "Each letter of the keyword determines the shift for the corresponding letter of the plaintext (A=0, B=1, ..., Z=25). The keyword repeats.",
        "use_case": "Historical military messaging and cryptography education.",
        "example": "Plaintext 'HELLO' with key 'KEY' gives 'RIJVS'.",
        "limitations": "Vulnerable to frequency analysis and Kasiski examination. Not safe for real-world secrets."
    },
    {
        "title": "AES-256-GCM",
        "explanation": "Advanced Encryption Standard with a 256-bit key in Galois/Counter Mode (GCM). It is a gold-standard modern symmetric cipher.",
        "how_it_works": "It encrypts data using a 256-bit key and a unique 12-byte random nonce, and also creates an authentication tag that detects any tampering.",
        "use_case": "HTTPS/TLS, disk encryption, VPNs, password managers, and secure file storage.",
        "example": "Encrypting a message produces base64-encoded (nonce + ciphertext + authentication tag).",
        "limitations": "Never reuse the same nonce with the same AES key, or confidentiality and integrity are broken."
    },
    {
        "title": "Hashing",
        "explanation": "Hashing converts any input into a fixed-length digital fingerprint called a digest.",
        "how_it_works": "A mathematical function mixes the input bits thoroughly. Even changing one letter produces a completely different hash.",
        "use_case": "Checking file integrity, verifying downloads, and safely storing passwords (with a salt and slow hash like Argon2/bcrypt).",
        "example": "The word 'hello' always produces the exact same SHA-256 hash.",
        "limitations": "Hashing is ONE-WAY — it is NOT encryption. You cannot decrypt a hash back into the original text."
    },
    {
        "title": "SHA-256 and SHA-512",
        "explanation": "Popular members of the SHA-2 family of cryptographic hash functions designed by the NSA and published by NIST.",
        "how_it_works": "SHA-256 always outputs 256 bits (64 hex characters). SHA-512 always outputs 512 bits (128 hex characters).",
        "use_case": "Digital certificates, Git commit IDs, software checksums, and digital signatures.",
        "example": "SHA-256('CipherLab') is always 64 hexadecimal characters long.",
        "limitations": "Because they are very fast, raw SHA-256/512 should not be used alone for storing user passwords without salting and stretching."
    },
    {
        "title": "RSA",
        "explanation": "RSA is a widely used asymmetric (public-key) cryptographic algorithm named after Rivest, Shamir, and Adleman.",
        "how_it_works": "Security relies on the difficulty of factoring the product of two very large prime numbers.",
        "use_case": "Digital signatures, TLS certificates, and securely exchanging symmetric keys.",
        "example": "Generating a 2048-bit RSA key pair creates a matching public key and private key.",
        "limitations": "RSA is much slower than AES, so it is used for signatures and small keys rather than encrypting large files."
    },
    {
        "title": "Public and Private Keys",
        "explanation": "In asymmetric cryptography, you have two mathematically linked keys instead of one shared secret.",
        "how_it_works": "Your public key can be shared with anyone. Your private key must be kept strictly secret.",
        "use_case": "In digital signatures, you sign with your private key and others verify with your public key.",
        "example": "Publishing your RSA public key on GitHub while keeping your private key safely offline.",
        "limitations": "If someone steals your private key, they can impersonate you and forge signatures."
    },
    {
        "title": "Digital Signatures",
        "explanation": "A digital signature proves two things: who created a message (authenticity) and that it was not changed (integrity).",
        "how_it_works": "The sender hashes the message and signs the hash with their private key. The receiver verifies it with the sender's public key.",
        "use_case": "Software updates, legal e-signatures, SSL/TLS certificates, and signed code.",
        "example": "Changing even a single space in a signed message causes verification to return INVALID.",
        "limitations": "A digital signature does not encrypt the message — anyone can still read the text unless it is also encrypted."
    },
    {
        "title": "RSA-PSS",
        "explanation": "Probabilistic Signature Scheme (PSS) is the modern, recommended padding method for RSA digital signatures.",
        "how_it_works": "It adds randomness (a salt) before signing with RSA and SHA-256, making every signature unique even for the same message.",
        "use_case": "Modern TLS, code signing, and secure authentication systems.",
        "example": "Signing 'Hello' twice with RSA-PSS produces two different valid signatures.",
        "limitations": "Always pair RSA-PSS with a strong hash like SHA-256 and a key size of at least 2048 bits."
    },
    {
        "title": "File Encryption",
        "explanation": "File encryption protects documents, images, and archives by converting their binary bytes into authenticated ciphertext.",
        "how_it_works": "CipherLab stores a small header ('CLAB' + version + 12-byte random nonce) followed by the AES-256-GCM encrypted bytes.",
        "use_case": "Backing up sensitive documents to USB drives or cloud storage.",
        "example": "Encrypting 'report.pdf' saves a separate 'report.pdf.clab' file without overwriting the original.",
        "limitations": "CipherLab loads the whole file into memory so AES-GCM can authenticate it in one step. Very large files need a lot of RAM."
    }
]


def load_db_config():
    config = {
        "host": os.environ.get("CIPHERLAB_DB_HOST", "localhost"),
        "port": int(os.environ.get("CIPHERLAB_DB_PORT", "3306")),
        "user": os.environ.get("CIPHERLAB_DB_USER", "root"),
        "password": os.environ.get("CIPHERLAB_DB_PASSWORD", "Karthi@0207"),
        "database": os.environ.get("CIPHERLAB_DB_NAME", "cipherlab"),
    }
    if os.path.exists(CONFIG_FILE):
        try:
            with open(CONFIG_FILE, "r", encoding="utf-8") as f:
                saved = json.load(f)
            for key in ["host", "port", "user", "password", "database"]:
                if key in saved and saved[key] != "":
                    config[key] = saved[key]
        except Exception:
            pass
    return config


def save_db_config(config):
    with open(CONFIG_FILE, "w", encoding="utf-8") as f:
        json.dump(config, f, indent=4)


def get_db_connection(config=None, include_database=True):
    if not MYSQL_AVAILABLE:
        raise RuntimeError("mysql-connector-python is not installed.")
    if config is None:
        config = load_db_config()
    params = {
        "host": config["host"],
        "port": int(config["port"]),
        "user": config["user"],
        "password": config["password"],
        "connection_timeout": 5,
    }
    if include_database:
        params["database"] = config["database"]
    return mysql.connector.connect(**params)


def init_database(config=None):
    if config is None:
        config = load_db_config()
    db_name = config["database"]
    if not db_name.replace("_", "").isalnum():
        raise ValueError("Database name can only contain letters, numbers, and underscores.")

    conn = get_db_connection(config, include_database=False)
    cursor = conn.cursor()
    cursor.execute(f"CREATE DATABASE IF NOT EXISTS `{db_name}`")
    conn.commit()
    cursor.close()
    conn.close()

    conn = get_db_connection(config, include_database=True)
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INT AUTO_INCREMENT PRIMARY KEY,
            username VARCHAR(100) UNIQUE NOT NULL,
            password_hash VARCHAR(255) NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS activity_logs (
            id INT AUTO_INCREMENT PRIMARY KEY,
            operation VARCHAR(100) NOT NULL,
            algorithm VARCHAR(100) NOT NULL,
            status VARCHAR(50) NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS learning_progress (
            id INT AUTO_INCREMENT PRIMARY KEY,
            topic VARCHAR(150) UNIQUE NOT NULL,
            completed BOOLEAN DEFAULT FALSE,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS saved_experiments (
            id INT AUTO_INCREMENT PRIMARY KEY,
            experiment_name VARCHAR(150) NOT NULL,
            algorithm VARCHAR(100) NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    conn.commit()
    cursor.close()
    conn.close()


def log_activity(operation, algorithm, status):
    if not MYSQL_AVAILABLE:
        return False
    conn = None
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        sql = "INSERT INTO activity_logs (operation, algorithm, status) VALUES (%s, %s, %s)"
        cursor.execute(sql, (operation, algorithm, status))
        conn.commit()
        cursor.close()
        return True
    except Exception:
        return False
    finally:
        if conn and conn.is_connected():
            conn.close()


def fetch_activity_logs(limit=100):
    conn = get_db_connection()
    cursor = conn.cursor()
    sql = "SELECT id, operation, algorithm, status, created_at FROM activity_logs ORDER BY id DESC LIMIT %s"
    cursor.execute(sql, (limit,))
    rows = cursor.fetchall()
    cursor.close()
    conn.close()
    return rows


def fetch_dashboard_stats():
    stats = {"total": 0, "files": 0, "hashes": 0, "completed_topics": 0}
    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute("SELECT COUNT(*) FROM activity_logs")
    stats["total"] = cursor.fetchone()[0]

    cursor.execute("SELECT COUNT(*) FROM activity_logs WHERE operation = %s AND status = %s", ("File Encrypt", "Success"))
    stats["files"] = cursor.fetchone()[0]

    cursor.execute("SELECT COUNT(*) FROM activity_logs WHERE operation = %s AND status = %s", ("Hash Generated", "Success"))
    stats["hashes"] = cursor.fetchone()[0]

    cursor.execute("SELECT COUNT(*) FROM learning_progress WHERE completed = TRUE")
    stats["completed_topics"] = cursor.fetchone()[0]

    cursor.close()
    conn.close()
    return stats


def set_topic_completed(topic, completed=True):
    conn = get_db_connection()
    cursor = conn.cursor()
    sql = """
        INSERT INTO learning_progress (topic, completed)
        VALUES (%s, %s)
        ON DUPLICATE KEY UPDATE completed = VALUES(completed)
    """
    cursor.execute(sql, (topic, completed))
    conn.commit()
    cursor.close()
    conn.close()


def get_completed_topics():
    completed = set()
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT topic FROM learning_progress WHERE completed = TRUE")
    for (topic,) in cursor.fetchall():
        completed.add(topic)
    cursor.close()
    conn.close()
    return completed

def caesar_cipher(text, shift, decrypt=False):
    if decrypt:
        shift = -shift
    result = []
    for char in text:
        if "A" <= char <= "Z":
            new_pos = (ord(char) - ord("A") + shift) % 26
            result.append(chr(ord("A") + new_pos))
        elif "a" <= char <= "z":
            new_pos = (ord(char) - ord("a") + shift) % 26
            result.append(chr(ord("a") + new_pos))
        else:
            result.append(char)
    return "".join(result)


def vigenere_cipher(text, key, decrypt=False):
    clean_key = "".join(ch for ch in key.upper() if "A" <= ch <= "Z")
    if not clean_key:
        raise ValueError("Key must contain at least one English letter (A-Z).")

    result = []
    key_index = 0
    for char in text:
        if "A" <= char <= "Z":
            shift = ord(clean_key[key_index % len(clean_key)]) - ord("A")
            if decrypt:
                shift = -shift
            new_pos = (ord(char) - ord("A") + shift) % 26
            result.append(chr(ord("A") + new_pos))
            key_index += 1
        elif "a" <= char <= "z":
            shift = ord(clean_key[key_index % len(clean_key)]) - ord("A")
            if decrypt:
                shift = -shift
            new_pos = (ord(char) - ord("a") + shift) % 26
            result.append(chr(ord("a") + new_pos))
            key_index += 1
        else:
            result.append(char)
    return "".join(result)

def generate_aes_key_b64():
    key_bytes = os.urandom(32)
    return base64.b64encode(key_bytes).decode("utf-8")


def decode_aes_key(key_b64):
    key_b64 = key_b64.strip()
    if not key_b64:
        raise ValueError("Please provide an AES-256 key.")
    try:
        key_bytes = base64.b64decode(key_b64, validate=True)
    except Exception:
        raise ValueError("The AES key is not valid base64 text.")
    if len(key_bytes) != 32:
        raise ValueError(f"AES-256 requires a 32-byte key (got {len(key_bytes)} bytes).")
    return key_bytes


def aes_encrypt_text(plaintext, key_b64):
    if not CRYPTO_AVAILABLE:
        raise RuntimeError("The 'cryptography' library is not installed.")
    key_bytes = decode_aes_key(key_b64)
    nonce = os.urandom(NONCE_SIZE)
    aesgcm = AESGCM(key_bytes)
    ciphertext = aesgcm.encrypt(nonce, plaintext.encode("utf-8"), None)
    combined = nonce + ciphertext
    return base64.b64encode(combined).decode("utf-8")


def aes_decrypt_text(token_b64, key_b64):
    if not CRYPTO_AVAILABLE:
        raise RuntimeError("The 'cryptography' library is not installed.")
    key_bytes = decode_aes_key(key_b64)
    try:
        combined = base64.b64decode(token_b64.strip(), validate=True)
    except Exception:
        raise ValueError("The encrypted text is not valid base64.")
    if len(combined) <= NONCE_SIZE:
        raise ValueError("The encrypted data is too short or corrupted.")
    nonce = combined[:NONCE_SIZE]
    ciphertext = combined[NONCE_SIZE:]
    aesgcm = AESGCM(key_bytes)
    try:
        plaintext_bytes = aesgcm.decrypt(nonce, ciphertext, None)
    except InvalidTag:
        raise ValueError("Decryption failed! Wrong key or the ciphertext was modified.")
    return plaintext_bytes.decode("utf-8")

def compute_hash(text, algorithm="SHA-256"):
    data = text.encode("utf-8")
    if algorithm == "SHA-256":
        return hashlib.sha256(data).hexdigest()
    elif algorithm == "SHA-512":
        return hashlib.sha512(data).hexdigest()
    else:
        raise ValueError("Unsupported hash algorithm.")


def verify_hash_constant_time(expected_hash, actual_hash):
    return hmac.compare_digest(expected_hash.strip().lower(), actual_hash.strip().lower())

def generate_rsa_keypair():
    if not CRYPTO_AVAILABLE:
        raise RuntimeError("The 'cryptography' library is not installed.")
    private_key = rsa.generate_private_key(public_exponent=65537, key_size=2048)
    public_key = private_key.public_key()
    return private_key, public_key


def public_key_to_pem(public_key):
    return public_key.public_bytes(
        encoding=serialization.Encoding.PEM,
        format=serialization.PublicFormat.SubjectPublicKeyInfo,
    ).decode("utf-8")


def sign_message_rsa(private_key, message):
    if not CRYPTO_AVAILABLE:
        raise RuntimeError("The 'cryptography' library is not installed.")
    signature = private_key.sign(
        message.encode("utf-8"),
        padding.PSS(
            mgf=padding.MGF1(hashes.SHA256()),
            salt_length=padding.PSS.MAX_LENGTH,
        ),
        hashes.SHA256(),
    )
    return base64.b64encode(signature).decode("utf-8")


def verify_signature_rsa(public_key_pem, message, signature_b64):
    if not CRYPTO_AVAILABLE:
        raise RuntimeError("The 'cryptography' library is not installed.")
    public_key = serialization.load_pem_public_key(public_key_pem.encode("utf-8"))
    signature = base64.b64decode(signature_b64.strip(), validate=True)
    try:
        public_key.verify(
            signature,
            message.encode("utf-8"),
            padding.PSS(
                mgf=padding.MGF1(hashes.SHA256()),
                salt_length=padding.PSS.MAX_LENGTH,
            ),
            hashes.SHA256(),
        )
        return True
    except InvalidSignature:
        return False

def encrypt_file_aes_gcm(input_path, output_path, key_b64):
    if not CRYPTO_AVAILABLE:
        raise RuntimeError("The 'cryptography' library is not installed.")
    if not os.path.isfile(input_path):
        raise FileNotFoundError("Selected input file does not exist.")
    if os.path.abspath(input_path) == os.path.abspath(output_path):
        raise ValueError("Output file must be different from the original file.")

    key_bytes = decode_aes_key(key_b64)
    nonce = os.urandom(NONCE_SIZE)
    aesgcm = AESGCM(key_bytes)

    with open(input_path, "rb") as f:
        data = f.read()

    ciphertext = aesgcm.encrypt(nonce, data, None)

    with open(output_path, "wb") as f:
        f.write(CLAB_MAGIC)
        f.write(CLAB_VERSION)
        f.write(nonce)
        f.write(ciphertext)


def decrypt_file_aes_gcm(input_path, output_path, key_b64):
    if not CRYPTO_AVAILABLE:
        raise RuntimeError("The 'cryptography' library is not installed.")
    if not os.path.isfile(input_path):
        raise FileNotFoundError("Selected encrypted file does not exist.")
    if os.path.abspath(input_path) == os.path.abspath(output_path):
        raise ValueError("Output file must be different from the encrypted file.")

    key_bytes = decode_aes_key(key_b64)

    with open(input_path, "rb") as f:
        raw = f.read()

    header_size = len(CLAB_MAGIC) + 1 + NONCE_SIZE
    if len(raw) <= header_size:
        raise ValueError("Invalid or corrupted CipherLab encrypted file.")
    if raw[:len(CLAB_MAGIC)] != CLAB_MAGIC:
        raise ValueError("This file does not have a valid CipherLab header.")
    if raw[len(CLAB_MAGIC):len(CLAB_MAGIC) + 1] != CLAB_VERSION:
        raise ValueError("Unsupported encrypted file version.")

    nonce = raw[len(CLAB_MAGIC) + 1:header_size]
    ciphertext = raw[header_size:]

    aesgcm = AESGCM(key_bytes)
    try:
        plaintext = aesgcm.decrypt(nonce, ciphertext, None)
    except InvalidTag:
        raise ValueError("Decryption failed! Incorrect key or corrupted file.")

    with open(output_path, "wb") as f:
        f.write(plaintext)

class CipherLabWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle(f"{APP_NAME} — Cybersecurity Learning Lab")
        self.resize(1180, 740)

        self.current_private_key = None
        self.current_public_key = None
        self.db_connected = False
        self.try_init_database(show_error=False)
        self.build_ui()
        self.switch_page(0)

    def try_init_database(self, show_error=False):
        try:
            init_database()
            self.db_connected = True
            return True, "Connected to MySQL database."
        except Exception as e:
            self.db_connected = False
            if show_error:
                QMessageBox.warning(self, "Database Connection Error", f"Could not connect to MySQL:\n\n{e}")
            return False, str(e)

    def build_ui(self):
        central = QWidget()
        self.setCentralWidget(central)
        main_layout = QHBoxLayout(central)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)

        sidebar = QFrame()
        sidebar.setObjectName("Sidebar")
        sidebar.setFixedWidth(235)
        side_layout = QVBoxLayout(sidebar)
        side_layout.setContentsMargins(14, 18, 14, 14)
        side_layout.setSpacing(6)

        logo = QLabel("🛡 CipherLab")
        logo.setObjectName("AppTitle")
        side_layout.addWidget(logo)

        subtitle = QLabel("Cybersecurity Learning Lab")
        subtitle.setObjectName("AppSubtitle")
        side_layout.addWidget(subtitle)
        side_layout.addSpacing(14)

        self.nav_buttons = []
        nav_items = [
            "  Dashboard",
            "  Classical Encryption",
            "  Modern Encryption",
            "  Hash Generator",
            "  Digital Signatures",
            "  File Encryption",
            "  Learning Centre",
            "  Activity History",
            "  Settings",
        ]
        for index, text in enumerate(nav_items):
            btn = QPushButton(text)
            btn.setObjectName("NavButton")
            btn.setCursor(Qt.CursorShape.PointingHandCursor)
            btn.clicked.connect(lambda checked, i=index: self.switch_page(i))
            side_layout.addWidget(btn)
            self.nav_buttons.append(btn)

        side_layout.addStretch()

        self.db_status_badge = QLabel()
        self.update_db_badge()
        side_layout.addWidget(self.db_status_badge)

        main_layout.addWidget(sidebar)

        self.pages = QStackedWidget()
        self.pages.addWidget(self.create_dashboard_page())
        self.pages.addWidget(self.create_classical_page())
        self.pages.addWidget(self.create_modern_page())
        self.pages.addWidget(self.create_hash_page())
        self.pages.addWidget(self.create_signature_page())
        self.pages.addWidget(self.create_file_page())
        self.pages.addWidget(self.create_learning_page())
        self.pages.addWidget(self.create_history_page())
        self.pages.addWidget(self.create_settings_page())
        main_layout.addWidget(self.pages)

    def update_db_badge(self):
        if self.db_connected:
            self.db_status_badge.setText("● MySQL: Connected")
            self.db_status_badge.setStyleSheet("color: #10b981; font-size: 12px; padding: 6px;")
        else:
            self.db_status_badge.setText("● MySQL: Disconnected")
            self.db_status_badge.setStyleSheet("color: #f59e0b; font-size: 12px; padding: 6px;")

    def switch_page(self, index):
        self.pages.setCurrentIndex(index)
        for i, btn in enumerate(self.nav_buttons):
            btn.setProperty("active", "true" if i == index else "false")
            btn.style().unpolish(btn)
            btn.style().polish(btn)

        if index == 0:
            self.refresh_dashboard()
        elif index == 6:
            self.refresh_learning_progress()
        elif index == 7:
            self.refresh_history()

    def copy_to_clipboard(self, text, label="Result"):
        if not text:
            QMessageBox.information(self, "Nothing to Copy", f"There is no {label.lower()} to copy yet.")
            return
        QApplication.clipboard().setText(text)
        QMessageBox.information(self, "Copied", f"{label} copied to clipboard!")

    def make_card(self):
        card = QFrame()
        card.setObjectName("Card")
        return card

    def create_dashboard_page(self):
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setContentsMargins(24, 22, 24, 22)
        layout.setSpacing(16)

        title = QLabel("Welcome to CipherLab")
        title.setObjectName("PageTitle")
        layout.addWidget(title)

        desc = QLabel(
            "CipherLab is your hands-on cybersecurity workbench for exploring classical ciphers, "
            "AES-256-GCM encryption, SHA hashing, RSA digital signatures, and secure file encryption."
        )
        desc.setWordWrap(True)
        desc.setStyleSheet("color: #94a3b8;")
        layout.addWidget(desc)

        if not CRYPTO_AVAILABLE:
            warn = QLabel("⚠ The 'cryptography' package is not installed yet. Modern Encryption, Digital Signatures, and File Encryption require it.")
            warn.setObjectName("WarningBanner")
            warn.setWordWrap(True)
            layout.addWidget(warn)

        
        stats_layout = QHBoxLayout()
        stats_layout.setSpacing(14)

        self.stat_total = self.create_stat_card(stats_layout, "Total Experiments")
        self.stat_files = self.create_stat_card(stats_layout, "Files Encrypted")
        self.stat_hashes = self.create_stat_card(stats_layout, "Hashes Generated")
        self.stat_topics = self.create_stat_card(stats_layout, "Topics Completed")
        layout.addLayout(stats_layout)

        quick_card = self.make_card()
        quick_layout = QVBoxLayout(quick_card)
        q_title = QLabel("Quick Access Tools")
        q_title.setObjectName("SectionTitle")
        quick_layout.addWidget(q_title)

        btn_row = QHBoxLayout()
        quick_buttons = [
            ("Classical Ciphers", 1),
            ("AES-256-GCM", 2),
            ("Hash Generator", 3),
            ("Digital Signatures", 4),
            ("File Encryption", 5),
        ]
        for label, idx in quick_buttons:
            btn = QPushButton(label)
            btn.setObjectName("SecondaryButton")
            btn.clicked.connect(lambda checked, i=idx: self.switch_page(i))
            btn_row.addWidget(btn)
        quick_layout.addLayout(btn_row)
        layout.addWidget(quick_card)

        recent_card = self.make_card()
        recent_layout = QVBoxLayout(recent_card)
        r_title = QLabel("Recent Activity")
        r_title.setObjectName("SectionTitle")
        recent_layout.addWidget(r_title)

        self.dash_table = QTableWidget(0, 4)
        self.dash_table.setHorizontalHeaderLabels(["Operation", "Algorithm", "Status", "Timestamp"])
        self.dash_table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.dash_table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        self.dash_table.setAlternatingRowColors(True)
        recent_layout.addWidget(self.dash_table)
        layout.addWidget(recent_card)

        return page

    def create_stat_card(self, parent_layout, label_text):
        card = self.make_card()
        v = QVBoxLayout(card)
        val_label = QLabel("0")
        val_label.setObjectName("StatValue")
        lbl = QLabel(label_text)
        lbl.setObjectName("StatLabel")
        v.addWidget(val_label)
        v.addWidget(lbl)
        parent_layout.addWidget(card)
        return val_label

    def refresh_dashboard(self):
        if not self.db_connected:
            self.stat_total.setText("—")
            self.stat_files.setText("—")
            self.stat_hashes.setText("—")
            self.stat_topics.setText("—")
            self.dash_table.setRowCount(0)
            return
        try:
            stats = fetch_dashboard_stats()
            self.stat_total.setText(str(stats["total"]))
            self.stat_files.setText(str(stats["files"]))
            self.stat_hashes.setText(str(stats["hashes"]))
            self.stat_topics.setText(f"{stats['completed_topics']}/{len(LEARNING_TOPICS)}")

            rows = fetch_activity_logs(limit=6)
            self.dash_table.setRowCount(len(rows))
            for r, (_, op, alg, status, ts) in enumerate(rows):
                self.dash_table.setItem(r, 0, QTableWidgetItem(str(op)))
                self.dash_table.setItem(r, 1, QTableWidgetItem(str(alg)))
                self.dash_table.setItem(r, 2, QTableWidgetItem(str(status)))
                self.dash_table.setItem(r, 3, QTableWidgetItem(str(ts)))
        except Exception:
            self.db_connected = False
            self.update_db_badge()

    def create_classical_page(self):
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setContentsMargins(24, 22, 24, 22)
        layout.setSpacing(14)

        title = QLabel("Classical Encryption")
        title.setObjectName("PageTitle")
        layout.addWidget(title)

        warning = QLabel(
            "Classical ciphers (Caesar & Vigenère) are easily broken "
            "and must NOT be used to protect real-world sensitive information."
        )
        warning.setObjectName("WarningBanner")
        warning.setWordWrap(True)
        layout.addWidget(warning)

        columns = QHBoxLayout()
        columns.setSpacing(14)

        caesar_card = self.make_card()
        cl = QVBoxLayout(caesar_card)
        c_title = QLabel("Caesar Cipher")
        c_title.setObjectName("SectionTitle")
        cl.addWidget(c_title)

        self.caesar_input = QTextEdit()
        self.caesar_input.setPlaceholderText("Enter text to encrypt or decrypt...")
        self.caesar_input.setMaximumHeight(110)
        cl.addWidget(self.caesar_input)

        shift_row = QHBoxLayout()
        shift_row.addWidget(QLabel("Shift Value (1–25):"))
        self.caesar_shift = QSpinBox()
        self.caesar_shift.setRange(1, 25)
        self.caesar_shift.setValue(3)
        shift_row.addWidget(self.caesar_shift)
        shift_row.addStretch()
        cl.addLayout(shift_row)

        c_btns = QHBoxLayout()
        c_enc = QPushButton("Encrypt")
        c_enc.setObjectName("PrimaryButton")
        c_enc.clicked.connect(lambda: self.run_caesar(decrypt=False))
        c_dec = QPushButton("Decrypt")
        c_dec.setObjectName("SecondaryButton")
        c_dec.clicked.connect(lambda: self.run_caesar(decrypt=True))
        c_copy = QPushButton("Copy Result")
        c_copy.setObjectName("SecondaryButton")
        c_copy.clicked.connect(lambda: self.copy_to_clipboard(self.caesar_output.toPlainText(), "Caesar result"))
        c_btns.addWidget(c_enc)
        c_btns.addWidget(c_dec)
        c_btns.addWidget(c_copy)
        cl.addLayout(c_btns)

        self.caesar_output = QTextEdit()
        self.caesar_output.setReadOnly(True)
        self.caesar_output.setPlaceholderText("Output will appear here...")
        cl.addWidget(self.caesar_output)
        columns.addWidget(caesar_card)

        vig_card = self.make_card()
        vl = QVBoxLayout(vig_card)
        v_title = QLabel("Vigenère Cipher")
        v_title.setObjectName("SectionTitle")
        vl.addWidget(v_title)

        self.vig_input = QTextEdit()
        self.vig_input.setPlaceholderText("Enter text to encrypt or decrypt...")
        self.vig_input.setMaximumHeight(110)
        vl.addWidget(self.vig_input)

        key_row = QHBoxLayout()
        key_row.addWidget(QLabel("Keyword (A-Z):"))
        self.vig_key = QLineEdit()
        self.vig_key.setPlaceholderText("e.g. CYBER")
        key_row.addWidget(self.vig_key)
        vl.addLayout(key_row)

        v_btns = QHBoxLayout()
        v_enc = QPushButton("Encrypt")
        v_enc.setObjectName("PrimaryButton")
        v_enc.clicked.connect(lambda: self.run_vigenere(decrypt=False))
        v_dec = QPushButton("Decrypt")
        v_dec.setObjectName("SecondaryButton")
        v_dec.clicked.connect(lambda: self.run_vigenere(decrypt=True))
        v_copy = QPushButton("Copy Result")
        v_copy.setObjectName("SecondaryButton")
        v_copy.clicked.connect(lambda: self.copy_to_clipboard(self.vig_output.toPlainText(), "Vigenère result"))
        v_btns.addWidget(v_enc)
        v_btns.addWidget(v_dec)
        v_btns.addWidget(v_copy)
        vl.addLayout(v_btns)

        self.vig_output = QTextEdit()
        self.vig_output.setReadOnly(True)
        self.vig_output.setPlaceholderText("Output will appear here...")
        vl.addWidget(self.vig_output)
        columns.addWidget(vig_card)

        layout.addLayout(columns)
        return page

    def run_caesar(self, decrypt=False):
        text = self.caesar_input.toPlainText()
        if not text:
            QMessageBox.warning(self, "Input Required", "Please enter some text for the Caesar Cipher.")
            return
        shift = self.caesar_shift.value()
        result = caesar_cipher(text, shift, decrypt=decrypt)
        self.caesar_output.setPlainText(result)
        log_activity("Classical Decrypt" if decrypt else "Classical Encrypt", "Caesar Cipher", "Success")

    def run_vigenere(self, decrypt=False):
        text = self.vig_input.toPlainText()
        key = self.vig_key.text()
        if not text:
            QMessageBox.warning(self, "Input Required", "Please enter some text for the Vigenère Cipher.")
            return
        try:
            result = vigenere_cipher(text, key, decrypt=decrypt)
            self.vig_output.setPlainText(result)
            log_activity("Classical Decrypt" if decrypt else "Classical Encrypt", "Vigenère Cipher", "Success")
        except ValueError as e:
            QMessageBox.warning(self, "Invalid Key", str(e))

    def create_modern_page(self):
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setContentsMargins(24, 22, 24, 22)
        layout.setSpacing(14)

        title = QLabel("Modern Encryption (AES-256-GCM)")
        title.setObjectName("PageTitle")
        layout.addWidget(title)

        info = QLabel(
            "AES-256-GCM provides authenticated encryption using a 256-bit key and a fresh random "
            "12-byte nonce for every encryption. Secret keys are never logged to the database."
        )
        info.setObjectName("InfoBanner")
        info.setWordWrap(True)
        layout.addWidget(info)

        card = self.make_card()
        cl = QVBoxLayout(card)
        cl.setSpacing(10)

        cl.addWidget(QLabel("AES-256 Secret Key (Base64):"))
        key_row = QHBoxLayout()
        self.aes_key_input = QLineEdit()
        self.aes_key_input.setPlaceholderText("Click 'Generate Key' or paste a base64 32-byte key...")
        key_row.addWidget(self.aes_key_input)

        gen_btn = QPushButton("Generate Key")
        gen_btn.setObjectName("SuccessButton")
        gen_btn.clicked.connect(self.on_generate_aes_key)
        copy_key_btn = QPushButton("Copy Key")
        copy_key_btn.setObjectName("SecondaryButton")
        copy_key_btn.clicked.connect(lambda: self.copy_to_clipboard(self.aes_key_input.text(), "AES key"))
        key_row.addWidget(gen_btn)
        key_row.addWidget(copy_key_btn)
        cl.addLayout(key_row)

        cl.addWidget(QLabel("Input Text (plaintext to encrypt OR base64 token to decrypt):"))
        self.aes_input = QTextEdit()
        self.aes_input.setPlaceholderText("Enter text here...")
        cl.addWidget(self.aes_input)

        btn_row = QHBoxLayout()
        enc_btn = QPushButton("Encrypt (AES-256-GCM)")
        enc_btn.setObjectName("PrimaryButton")
        enc_btn.clicked.connect(self.on_aes_encrypt)
        dec_btn = QPushButton("Decrypt")
        dec_btn.setObjectName("SecondaryButton")
        dec_btn.clicked.connect(self.on_aes_decrypt)
        copy_out_btn = QPushButton("Copy Output")
        copy_out_btn.setObjectName("SecondaryButton")
        copy_out_btn.clicked.connect(lambda: self.copy_to_clipboard(self.aes_output.toPlainText(), "AES output"))
        btn_row.addWidget(enc_btn)
        btn_row.addWidget(dec_btn)
        btn_row.addWidget(copy_out_btn)
        btn_row.addStretch()
        cl.addLayout(btn_row)

        cl.addWidget(QLabel("Output:"))
        self.aes_output = QTextEdit()
        self.aes_output.setReadOnly(True)
        self.aes_output.setPlaceholderText("Encrypted or decrypted output will appear here...")
        cl.addWidget(self.aes_output)

        self.aes_status = QLabel("Status: Ready")
        self.aes_status.setStyleSheet("color: #94a3b8;")
        cl.addWidget(self.aes_status)

        layout.addWidget(card)
        return page

    def on_generate_aes_key(self):
        self.aes_key_input.setText(generate_aes_key_b64())
        self.aes_status.setText("Status: Generated new 256-bit AES key. Save it safely!")
        self.aes_status.setStyleSheet("color: #10b981;")

    def on_aes_encrypt(self):
        text = self.aes_input.toPlainText()
        key = self.aes_key_input.text()
        if not text:
            QMessageBox.warning(self, "Input Required", "Please enter text to encrypt.")
            return
        try:
            encrypted = aes_encrypt_text(text, key)
            self.aes_output.setPlainText(encrypted)
            self.aes_status.setText("Status: Encrypted successfully with a fresh random nonce.")
            self.aes_status.setStyleSheet("color: #10b981;")
            log_activity("Text Encrypt", "AES-256-GCM", "Success")
        except Exception as e:
            self.aes_status.setText(f"Status: Error — {e}")
            self.aes_status.setStyleSheet("color: #ef4444;")
            log_activity("Text Encrypt", "AES-256-GCM", "Failed")
            QMessageBox.critical(self, "Encryption Error", str(e))

    def on_aes_decrypt(self):
        token = self.aes_input.toPlainText()
        key = self.aes_key_input.text()
        if not token:
            QMessageBox.warning(self, "Input Required", "Please paste the encrypted base64 text to decrypt.")
            return
        try:
            decrypted = aes_decrypt_text(token, key)
            self.aes_output.setPlainText(decrypted)
            self.aes_status.setText("Status: Decrypted and authenticated successfully.")
            self.aes_status.setStyleSheet("color: #10b981;")
            log_activity("Text Decrypt", "AES-256-GCM", "Success")
        except Exception as e:
            self.aes_status.setText(f"Status: Error — {e}")
            self.aes_status.setStyleSheet("color: #ef4444;")
            log_activity("Text Decrypt", "AES-256-GCM", "Failed")
            QMessageBox.critical(self, "Decryption Error", str(e))

    def create_hash_page(self):
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setContentsMargins(24, 22, 24, 22)
        layout.setSpacing(14)

        title = QLabel("Hash Generator (SHA-256 & SHA-512)")
        title.setObjectName("PageTitle")
        layout.addWidget(title)

        info = QLabel(
            "Hashing is ONE-WAY — it is NOT encryption. You cannot reverse a hash back into the original text."
        )
        info.setObjectName("InfoBanner")
        layout.addWidget(info)

        card = self.make_card()
        cl = QVBoxLayout(card)
        cl.setSpacing(10)

        cl.addWidget(QLabel("Input Text:"))
        self.hash_input = QTextEdit()
        self.hash_input.setPlaceholderText("Enter text to hash...")
        self.hash_input.setMaximumHeight(110)
        cl.addWidget(self.hash_input)

        btn_row = QHBoxLayout()
        sha256_btn = QPushButton("Generate SHA-256")
        sha256_btn.setObjectName("PrimaryButton")
        sha256_btn.clicked.connect(lambda: self.on_generate_hash("SHA-256"))
        sha512_btn = QPushButton("Generate SHA-512")
        sha512_btn.setObjectName("PrimaryButton")
        sha512_btn.clicked.connect(lambda: self.on_generate_hash("SHA-512"))
        copy_btn = QPushButton("Copy Hash")
        copy_btn.setObjectName("SecondaryButton")
        copy_btn.clicked.connect(lambda: self.copy_to_clipboard(self.hash_output.toPlainText(), "Hash"))
        btn_row.addWidget(sha256_btn)
        btn_row.addWidget(sha512_btn)
        btn_row.addWidget(copy_btn)
        btn_row.addStretch()
        cl.addLayout(btn_row)

        cl.addWidget(QLabel("Generated Hash:"))
        self.hash_output = QTextEdit()
        self.hash_output.setReadOnly(True)
        self.hash_output.setMaximumHeight(90)
        cl.addWidget(self.hash_output)

        cl.addWidget(QLabel("Hash Verification — paste an expected hash to compare safely:"))
        verify_row = QHBoxLayout()
        self.hash_compare_input = QLineEdit()
        self.hash_compare_input.setPlaceholderText("Paste expected SHA-256 or SHA-512 hash...")
        verify_btn = QPushButton("Verify Match")
        verify_btn.setObjectName("SuccessButton")
        verify_btn.clicked.connect(self.on_verify_hash)
        verify_row.addWidget(self.hash_compare_input)
        verify_row.addWidget(verify_btn)
        cl.addLayout(verify_row)

        self.hash_verify_label = QLabel("")
        self.hash_verify_label.setStyleSheet("font-weight: bold; font-size: 14px;")
        cl.addWidget(self.hash_verify_label)

        layout.addWidget(card)
        layout.addStretch()
        return page

    def on_generate_hash(self, algorithm):
        text = self.hash_input.toPlainText()
        if not text:
            QMessageBox.warning(self, "Input Required", "Please enter text to hash.")
            return
        digest = compute_hash(text, algorithm)
        self.hash_output.setPlainText(digest)
        self.hash_verify_label.setText("")
        log_activity("Hash Generated", algorithm, "Success")

    def on_verify_hash(self):
        generated = self.hash_output.toPlainText().strip()
        expected = self.hash_compare_input.text().strip()
        if not generated:
            QMessageBox.warning(self, "Missing Hash", "Please generate a hash first.")
            return
        if not expected:
            QMessageBox.warning(self, "Missing Comparison", "Please paste an expected hash to compare.")
            return
        if verify_hash_constant_time(expected, generated):
            self.hash_verify_label.setText("✔ MATCH — The hashes are identical.")
            self.hash_verify_label.setStyleSheet("color: #10b981; font-weight: bold; font-size: 14px;")
            log_activity("Hash Verify", "Constant-Time Compare", "Match")
        else:
            self.hash_verify_label.setText("✘ MISMATCH — The hashes do NOT match.")
            self.hash_verify_label.setStyleSheet("color: #ef4444; font-weight: bold; font-size: 14px;")
            log_activity("Hash Verify", "Constant-Time Compare", "Mismatch")

    def create_signature_page(self):
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setContentsMargins(24, 22, 24, 22)
        layout.setSpacing(12)

        title = QLabel("Digital Signatures (RSA-2048 / RSA-PSS + SHA-256)")
        title.setObjectName("PageTitle")
        layout.addWidget(title)

        card = self.make_card()
        cl = QVBoxLayout(card)
        cl.setSpacing(10)

        key_btns = QHBoxLayout()
        gen_rsa_btn = QPushButton("Generate RSA-2048 Key Pair")
        gen_rsa_btn.setObjectName("SuccessButton")
        gen_rsa_btn.clicked.connect(self.on_generate_rsa)
        export_priv_btn = QPushButton("Export Private Key (PEM)")
        export_priv_btn.setObjectName("SecondaryButton")
        export_priv_btn.clicked.connect(self.on_export_private_key)
        copy_pub_btn = QPushButton("Copy Public Key")
        copy_pub_btn.setObjectName("SecondaryButton")
        copy_pub_btn.clicked.connect(lambda: self.copy_to_clipboard(self.rsa_pub_display.toPlainText(), "Public key"))
        key_btns.addWidget(gen_rsa_btn)
        key_btns.addWidget(export_priv_btn)
        key_btns.addWidget(copy_pub_btn)
        key_btns.addStretch()
        cl.addLayout(key_btns)

        cl.addWidget(QLabel("Public Key (safe to share):"))
        self.rsa_pub_display = QTextEdit()
        self.rsa_pub_display.setReadOnly(True)
        self.rsa_pub_display.setMaximumHeight(110)
        self.rsa_pub_display.setPlaceholderText("Generate a key pair to display the public key...")
        cl.addWidget(self.rsa_pub_display)

        cl.addWidget(QLabel("Message to Sign / Verify:"))
        self.rsa_message = QTextEdit()
        self.rsa_message.setMaximumHeight(80)
        self.rsa_message.setPlaceholderText("Enter a message...")
        cl.addWidget(self.rsa_message)

        action_row = QHBoxLayout()
        sign_btn = QPushButton("Sign Message (RSA-PSS)")
        sign_btn.setObjectName("PrimaryButton")
        sign_btn.clicked.connect(self.on_sign_message)
        verify_btn = QPushButton("Verify Signature")
        verify_btn.setObjectName("SuccessButton")
        verify_btn.clicked.connect(self.on_verify_signature)
        copy_sig_btn = QPushButton("Copy Signature")
        copy_sig_btn.setObjectName("SecondaryButton")
        copy_sig_btn.clicked.connect(lambda: self.copy_to_clipboard(self.rsa_signature.toPlainText(), "Signature"))
        action_row.addWidget(sign_btn)
        action_row.addWidget(verify_btn)
        action_row.addWidget(copy_sig_btn)
        action_row.addStretch()
        cl.addLayout(action_row)

        cl.addWidget(QLabel("Signature (Base64):"))
        self.rsa_signature = QTextEdit()
        self.rsa_signature.setMaximumHeight(90)
        self.rsa_signature.setPlaceholderText("Generated signature or paste one to verify...")
        cl.addWidget(self.rsa_signature)

        self.rsa_verify_status = QLabel("Status: No signature verified yet.")
        self.rsa_verify_status.setStyleSheet("font-weight: bold; font-size: 14px; color: #94a3b8;")
        cl.addWidget(self.rsa_verify_status)

        layout.addWidget(card)
        return page

    def on_generate_rsa(self):
        try:
            self.current_private_key, self.current_public_key = generate_rsa_keypair()
            self.rsa_pub_display.setPlainText(public_key_to_pem(self.current_public_key))
            self.rsa_verify_status.setText("Status: New RSA-2048 key pair generated (private key kept in memory only).")
            self.rsa_verify_status.setStyleSheet("font-weight: bold; font-size: 14px; color: #10b981;")
            log_activity("Key Generation", "RSA-2048", "Success")
        except Exception as e:
            QMessageBox.critical(self, "RSA Error", str(e))

    def on_export_private_key(self):
        if not self.current_private_key:
            QMessageBox.warning(self, "No Key", "Please generate an RSA key pair first.")
            return
        file_path, _ = QFileDialog.getSaveFileName(self, "Export Private Key", "private_key.pem", "PEM Files (*.pem)")
        if not file_path:
            return
        try:
            pem_bytes = self.current_private_key.private_bytes(
                encoding=serialization.Encoding.PEM,
                format=serialization.PrivateFormat.PKCS8,
                encryption_algorithm=serialization.NoEncryption(),
            )
            with open(file_path, "wb") as f:
                f.write(pem_bytes)
            log_activity("Private Key Export", "RSA-2048", "Success")
            QMessageBox.information(
                self,
                "Exported",
                "Private key saved! Keep this file strictly secret and never upload it to GitHub."
            )
        except Exception as e:
            QMessageBox.critical(self, "Export Error", str(e))

    def on_sign_message(self):
        if not self.current_private_key:
            QMessageBox.warning(self, "No Key", "Please generate an RSA key pair first.")
            return
        msg = self.rsa_message.toPlainText()
        if not msg:
            QMessageBox.warning(self, "Empty Message", "Please enter a message to sign.")
            return
        try:
            sig = sign_message_rsa(self.current_private_key, msg)
            self.rsa_signature.setPlainText(sig)
            self.rsa_verify_status.setText("Status: Message signed successfully with RSA-PSS + SHA-256.")
            self.rsa_verify_status.setStyleSheet("font-weight: bold; font-size: 14px; color: #22d3ee;")
            log_activity("Sign Message", "RSA-PSS / SHA-256", "Success")
        except Exception as e:
            QMessageBox.critical(self, "Signing Error", str(e))

    def on_verify_signature(self):
        pub_pem = self.rsa_pub_display.toPlainText().strip()
        msg = self.rsa_message.toPlainText()
        sig = self.rsa_signature.toPlainText().strip()
        if not pub_pem or not msg or not sig:
            QMessageBox.warning(self, "Missing Data", "Public key, message, and signature are all required.")
            return
        try:
            is_valid = verify_signature_rsa(pub_pem, msg, sig)
            if is_valid:
                self.rsa_verify_status.setText("✔ VALID — Signature verified! Message is authentic and unmodified.")
                self.rsa_verify_status.setStyleSheet("font-weight: bold; font-size: 14px; color: #10b981;")
                log_activity("Verify Signature", "RSA-PSS / SHA-256", "VALID")
            else:
                self.rsa_verify_status.setText("✘ INVALID — Signature does NOT match this message or public key.")
                self.rsa_verify_status.setStyleSheet("font-weight: bold; font-size: 14px; color: #ef4444;")
                log_activity("Verify Signature", "RSA-PSS / SHA-256", "INVALID")
        except Exception as e:
            self.rsa_verify_status.setText(f"✘ INVALID — {e}")
            self.rsa_verify_status.setStyleSheet("font-weight: bold; font-size: 14px; color: #ef4444;")
            log_activity("Verify Signature", "RSA-PSS / SHA-256", "Failed")

    def create_file_page(self):
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setContentsMargins(24, 22, 24, 22)
        layout.setSpacing(14)

        title = QLabel("File Encryption (AES-256-GCM)")
        title.setObjectName("PageTitle")
        layout.addWidget(title)

        note = QLabel(
            "Note: Original files are never overwritten. Files are loaded into memory so AES-256-GCM "
            "can authenticate the entire file in one step (suitable for typical documents, not multi-GB videos)."
        )
        note.setObjectName("InfoBanner")
        note.setWordWrap(True)
        layout.addWidget(note)

        card = self.make_card()
        cl = QVBoxLayout(card)
        cl.setSpacing(12)

        cl.addWidget(QLabel("AES-256 File Key (Base64):"))
        key_row = QHBoxLayout()
        self.file_key_input = QLineEdit()
        self.file_key_input.setPlaceholderText("Generate or paste your 32-byte base64 key...")
        f_gen_btn = QPushButton("Generate Key")
        f_gen_btn.setObjectName("SuccessButton")
        f_gen_btn.clicked.connect(lambda: self.file_key_input.setText(generate_aes_key_b64()))
        f_copy_btn = QPushButton("Copy Key")
        f_copy_btn.setObjectName("SecondaryButton")
        f_copy_btn.clicked.connect(lambda: self.copy_to_clipboard(self.file_key_input.text(), "File key"))
        key_row.addWidget(self.file_key_input)
        key_row.addWidget(f_gen_btn)
        key_row.addWidget(f_copy_btn)
        cl.addLayout(key_row)

        cl.addWidget(QLabel("Selected File:"))
        file_row = QHBoxLayout()
        self.file_path_input = QLineEdit()
        self.file_path_input.setPlaceholderText("Browse and select a file...")
        browse_btn = QPushButton("Browse File")
        browse_btn.setObjectName("SecondaryButton")
        browse_btn.clicked.connect(self.on_browse_file)
        file_row.addWidget(self.file_path_input)
        file_row.addWidget(browse_btn)
        cl.addLayout(file_row)

        action_row = QHBoxLayout()
        enc_file_btn = QPushButton("Encrypt File → .clab")
        enc_file_btn.setObjectName("PrimaryButton")
        enc_file_btn.clicked.connect(self.on_encrypt_file)
        dec_file_btn = QPushButton("Decrypt .clab File")
        dec_file_btn.setObjectName("SecondaryButton")
        dec_file_btn.clicked.connect(self.on_decrypt_file)
        action_row.addWidget(enc_file_btn)
        action_row.addWidget(dec_file_btn)
        action_row.addStretch()
        cl.addLayout(action_row)

        self.file_status = QLabel("Status: Ready")
        self.file_status.setStyleSheet("color: #94a3b8; font-weight: bold;")
        cl.addWidget(self.file_status)

        layout.addWidget(card)
        layout.addStretch()
        return page

    def on_browse_file(self):
        path, _ = QFileDialog.getOpenFileName(self, "Select File")
        if path:
            self.file_path_input.setText(path)

    def on_encrypt_file(self):
        in_path = self.file_path_input.text().strip()
        key = self.file_key_input.text().strip()
        if not in_path:
            QMessageBox.warning(self, "Missing File", "Please select a file to encrypt.")
            return
        out_path, _ = QFileDialog.getSaveFileName(self, "Save Encrypted File", in_path + ".clab", "CipherLab Files (*.clab);;All Files (*)")
        if not out_path:
            return
        try:
            encrypt_file_aes_gcm(in_path, out_path, key)
            self.file_status.setText(f"✔ Encrypted saved to: {out_path}")
            self.file_status.setStyleSheet("color: #10b981; font-weight: bold;")
            log_activity("File Encrypt", "AES-256-GCM", "Success")
            QMessageBox.information(self, "Success", "File encrypted safely! Remember to save your key.")
        except Exception as e:
            self.file_status.setText(f"✘ Error: {e}")
            self.file_status.setStyleSheet("color: #ef4444; font-weight: bold;")
            log_activity("File Encrypt", "AES-256-GCM", "Failed")
            QMessageBox.critical(self, "File Encryption Error", str(e))

    def on_decrypt_file(self):
        in_path = self.file_path_input.text().strip()
        key = self.file_key_input.text().strip()
        if not in_path:
            QMessageBox.warning(self, "Missing File", "Please select an encrypted (.clab) file.")
            return
        default_out = in_path[:-5] if in_path.endswith(".clab") else in_path + ".decrypted"
        out_path, _ = QFileDialog.getSaveFileName(self, "Save Decrypted File", default_out, "All Files (*)")
        if not out_path:
            return
        try:
            decrypt_file_aes_gcm(in_path, out_path, key)
            self.file_status.setText(f"✔ Decrypted saved to: {out_path}")
            self.file_status.setStyleSheet("color: #10b981; font-weight: bold;")
            log_activity("File Decrypt", "AES-256-GCM", "Success")
            QMessageBox.information(self, "Success", "File decrypted and verified successfully!")
        except Exception as e:
            self.file_status.setText(f"✘ Error: {e}")
            self.file_status.setStyleSheet("color: #ef4444; font-weight: bold;")
            log_activity("File Decrypt", "AES-256-GCM", "Failed")
            QMessageBox.critical(self, "File Decryption Error", str(e))

    def create_learning_page(self):
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setContentsMargins(24, 22, 24, 22)
        layout.setSpacing(12)

        title = QLabel("Learning Centre")
        title.setObjectName("PageTitle")
        layout.addWidget(title)

        split = QHBoxLayout()
        split.setSpacing(14)

        self.topic_list = QListWidget()
        self.topic_list.setFixedWidth(250)
        for t in LEARNING_TOPICS:
            self.topic_list.addItem(t["title"])
        self.topic_list.currentRowChanged.connect(self.display_learning_topic)
        split.addWidget(self.topic_list)

        content_card = self.make_card()
        cl = QVBoxLayout(content_card)
        cl.setSpacing(10)

        self.topic_title_label = QLabel("Select a topic")
        self.topic_title_label.setObjectName("SectionTitle")
        cl.addWidget(self.topic_title_label)

        self.topic_body = QTextEdit()
        self.topic_body.setReadOnly(True)
        cl.addWidget(self.topic_body)

        self.mark_done_btn = QPushButton("Mark Topic as Completed")
        self.mark_done_btn.setObjectName("SuccessButton")
        self.mark_done_btn.clicked.connect(self.on_mark_topic_done)
        cl.addWidget(self.mark_done_btn)

        split.addWidget(content_card)
        layout.addLayout(split)

        self.topic_list.setCurrentRow(0)
        return page

    def display_learning_topic(self, index):
        if index < 0 or index >= len(LEARNING_TOPICS):
            return
        t = LEARNING_TOPICS[index]
        self.topic_title_label.setText(t["title"])
        html = (
            f"<h3 style='color:#22d3ee;'>Simple Explanation</h3><p>{t['explanation']}</p>"
            f"<h3 style='color:#22d3ee;'>How It Works</h3><p>{t['how_it_works']}</p>"
            f"<h3 style='color:#22d3ee;'>Real-World Use Case</h3><p>{t['use_case']}</p>"
            f"<h3 style='color:#22d3ee;'>Small Example</h3><p>{t['example']}</p>"
            f"<h3 style='color:#fcd34d;'>Security Limitations</h3><p>{t['limitations']}</p>"
        )
        self.topic_body.setHtml(html)

    def on_mark_topic_done(self):
        row = self.topic_list.currentRow()
        if row < 0:
            return
        topic_name = LEARNING_TOPICS[row]["title"]
        if not self.db_connected:
            QMessageBox.information(self, "MySQL Disconnected", "Connect to MySQL in Settings to save your learning progress.")
            return
        try:
            set_topic_completed(topic_name, True)
            log_activity("Learning Completed", topic_name, "Success")
            self.refresh_learning_progress()
            QMessageBox.information(self, "Progress Saved", f"Marked '{topic_name}' as completed!")
        except Exception as e:
            QMessageBox.critical(self, "Database Error", str(e))

    def refresh_learning_progress(self):
        completed = set()
        if self.db_connected:
            try:
                completed = get_completed_topics()
            except Exception:
                pass
        for i, t in enumerate(LEARNING_TOPICS):
            prefix = "✔ " if t["title"] in completed else ""
            self.topic_list.item(i).setText(prefix + t["title"])

    def create_history_page(self):
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setContentsMargins(24, 22, 24, 22)
        layout.setSpacing(12)

        top = QHBoxLayout()
        title = QLabel("Activity History")
        title.setObjectName("PageTitle")
        top.addWidget(title)
        top.addStretch()

        refresh_btn = QPushButton("Refresh")
        refresh_btn.setObjectName("PrimaryButton")
        refresh_btn.clicked.connect(self.refresh_history)
        top.addWidget(refresh_btn)
        layout.addLayout(top)

        info = QLabel("For your privacy, CipherLab never stores passwords, secret keys, private keys, or message contents.")
        info.setObjectName("InfoBanner")
        layout.addWidget(info)

        self.history_table = QTableWidget(0, 5)
        self.history_table.setHorizontalHeaderLabels(["ID", "Operation", "Algorithm", "Status", "Timestamp"])
        self.history_table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.history_table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        self.history_table.setAlternatingRowColors(True)
        layout.addWidget(self.history_table)
        return page

    def refresh_history(self):
        if not self.db_connected:
            self.history_table.setRowCount(0)
            return
        try:
            rows = fetch_activity_logs(limit=200)
            self.history_table.setRowCount(len(rows))
            for r, (rid, op, alg, status, ts) in enumerate(rows):
                self.history_table.setItem(r, 0, QTableWidgetItem(str(rid)))
                self.history_table.setItem(r, 1, QTableWidgetItem(str(op)))
                self.history_table.setItem(r, 2, QTableWidgetItem(str(alg)))
                self.history_table.setItem(r, 3, QTableWidgetItem(str(status)))
                self.history_table.setItem(r, 4, QTableWidgetItem(str(ts)))
        except Exception as e:
            QMessageBox.warning(self, "Database Error", f"Could not load activity history:\n\n{e}")

    def create_settings_page(self):
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setContentsMargins(24, 22, 24, 22)
        layout.setSpacing(14)

        title = QLabel("Settings — MySQL Database")
        title.setObjectName("PageTitle")
        layout.addWidget(title)

        info = QLabel(
            "Database credentials are saved locally in 'db_config.json' (excluded from Git). "
            "No passwords are hardcoded in the source code."
        )
        info.setObjectName("InfoBanner")
        info.setWordWrap(True)
        layout.addWidget(info)

        card = self.make_card()
        form = QFormLayout(card)
        form.setSpacing(12)

        cfg = load_db_config()
        self.db_host = QLineEdit(str(cfg["host"]))
        self.db_port = QSpinBox()
        self.db_port.setRange(1, 65535)
        self.db_port.setValue(int(cfg["port"]))
        self.db_user = QLineEdit(str(cfg["user"]))
        self.db_password = QLineEdit(str(cfg["password"]))
        self.db_password.setEchoMode(QLineEdit.EchoMode.Password)
        self.db_name = QLineEdit(str(cfg["database"]))

        form.addRow("MySQL Host:", self.db_host)
        form.addRow("Port:", self.db_port)
        form.addRow("Username:", self.db_user)
        form.addRow("Password:", self.db_password)
        form.addRow("Database Name:", self.db_name)

        btn_row = QHBoxLayout()
        save_btn = QPushButton("Save & Connect")
        save_btn.setObjectName("SuccessButton")
        save_btn.clicked.connect(self.on_save_db_settings)
        btn_row.addWidget(save_btn)
        btn_row.addStretch()
        form.addRow("", btn_row)

        self.settings_status = QLabel("")
        form.addRow("Status:", self.settings_status)

        layout.addWidget(card)
        layout.addStretch()
        return page

    def on_save_db_settings(self):
        cfg = {
            "host": self.db_host.text().strip() or "localhost",
            "port": self.db_port.value(),
            "user": self.db_user.text().strip() or "root",
            "password": self.db_password.text(),
            "database": self.db_name.text().strip() or "cipherlab",
        }
        try:
            save_db_config(cfg)
            ok, msg = self.try_init_database(show_error=False)
            self.update_db_badge()
            if ok:
                self.settings_status.setText("✔ Connected! Database and tables are ready.")
                self.settings_status.setStyleSheet("color: #10b981; font-weight: bold;")
                QMessageBox.information(self, "Connected", "Successfully connected to MySQL and initialized tables!")
            else:
                self.settings_status.setText(f"✘ Failed: {msg}")
                self.settings_status.setStyleSheet("color: #ef4444; font-weight: bold;")
                QMessageBox.warning(self, "Connection Failed", f"Saved settings, but could not connect:\n\n{msg}")
        except Exception as e:
            QMessageBox.critical(self, "Settings Error", str(e))

def main():
    app = QApplication(sys.argv)
    app.setStyleSheet(DARK_STYLE)
    window = CipherLabWindow()
    window.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
