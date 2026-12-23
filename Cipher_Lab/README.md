# CipherLab

**CipherLab** is a beginner-friendly cybersecurity learning and experimentation desktop application built with **Python**, **PyQt6**, **MySQL**, and the **cryptography** library.

It was designed as a student portfolio project with a modern dark cybersecurity interface and simple, readable, well-commented single-file source code (`main.py`).

---

## Features

1. **Dashboard** — Live statistics from MySQL (total experiments, files encrypted, hashes generated), recent activity feed, and quick-access buttons.
2. **Classical Encryption** — Caesar Cipher and Vigenère Cipher (for educational purposes, with clear security warnings).
3. **Modern Encryption** — Authenticated **AES-256-GCM** text encryption/decryption with cryptographically secure random nonces (`os.urandom(12)`), base64 key generation, and safe copy/export.
4. **Hash Generator** — **SHA-256** and **SHA-512** hashing via `hashlib`, plus constant-time hash verification (`hmac.compare_digest`).
5. **Digital Signatures** — **RSA-2048** key pair generation, optional password-protected private key export, **RSA-PSS + SHA-256** signing, and **VALID / INVALID** verification.
6. **File Encryption** — Real **AES-256-GCM** file encryption and decryption using a custom `.clab` format (magic header + version + 12-byte nonce + ciphertext/tag). Original files are never overwritten.
7. **Learning Centre** — 13 beginner-friendly cryptography lessons with real-world use cases, examples, security limitations, and completion tracking saved to MySQL.
8. **Activity History** — Real MySQL activity log table (never stores plaintext passwords, secret keys, private keys, decrypted file contents, or user messages).
9. **Settings** — Configure MySQL connection settings (saved locally to `db_config.json`, excluded from Git) and test/reconnect anytime.

---

## Technology Stack

- **Language:** Python 3.10+
- **GUI:** PyQt6
- **Database:** MySQL (`mysql-connector-python`)
- **Cryptography:** `cryptography` (AES-256-GCM, RSA-PSS) & `hashlib` (SHA-256, SHA-512)
- **Packaging:** PyInstaller

---

## Project Structure

```text
cipherLab/
├── main.py                  # Complete application (UI, crypto, database)
├── requirements.txt         # Python dependencies
├── db_config.example.json   # Template for local MySQL settings
├── .gitignore               # Excludes secrets, build files, and cache
└── README.md                # Project documentation
```

---

## Setup Guide (Beginner-Friendly)

### 1. Install Python Packages

Open the `cipherLab` folder in **VS Code**:
- Install the **Python** extension from the Extensions view.
- Select your Python interpreter from the bottom-right status bar.
- Open the **Python Packages** panel or use VS Code's integrated terminal if needed to install the packages in `requirements.txt`:
  - `PyQt6`
  - `cryptography`
  - `mysql-connector-python`
  - `pyinstaller` (only needed when building an `.exe`)

### 2. Set Up MySQL (Using MySQL Workbench)

1. Open **MySQL Workbench** and make sure your local MySQL server is running.
2. CipherLab automatically creates the `cipherlab` database and its tables (`users`, `activity_logs`, `learning_progress`, `saved_experiments`) on startup.
3. Make a copy of `db_config.example.json`, rename it to `db_config.json`, and enter your MySQL username and password — **or** enter them directly inside CipherLab's **Settings** page.
4. `db_config.json` is listed in `.gitignore` so your password is never pushed to GitHub.

### 3. Run CipherLab

Open `main.py` in VS Code and click the **Run Python File** play button (top-right corner).

---

## Packaging as a Windows `.exe` (PyInstaller)

When you are ready to share CipherLab as a standalone desktop executable:
1. Ensure `pyinstaller` is installed.
2. Run PyInstaller on `main.py` with the windowed option (`--onefile --windowed --name CipherLab main.py`).
3. The finished executable will be created inside the `dist/` folder as `CipherLab.exe`.

---

## Security Notes

- **No hardcoded secrets:** Database credentials are loaded from environment variables or a local `db_config.json` file excluded from Git.
- **No sensitive logging:** Activity logs only record the operation type, algorithm, status, and timestamp.
- **Classical ciphers:** Caesar and Vigenère are included strictly for learning and must never be used to protect real data.
- **File encryption memory note:** File encryption reads the whole file into memory so that AES-256-GCM can authenticate it in one pass. Very large files (hundreds of MBs or GBs) require significant RAM.

---

## License

Built for educational and portfolio purposes.
