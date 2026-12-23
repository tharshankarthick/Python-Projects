# 🐍 Python Projects

A collection of Python mini-projects covering image processing, puzzle solving, terminal utilities, data visualization, encryption, and more.

---

## 📂 Projects

### 1. 🖼️ Image Resizer (`resize.py`)

A simple batch image resizer that processes all `.jpg`, `.jpeg`, and `.png` images from a given folder and resizes them to **800×600** pixels.

#### Features
- Accepts a folder path as input
- Supports `.jpg`, `.jpeg`, and `.png` formats
- Saves resized images to a `resized/` output folder (created automatically)

#### Requirements
```
Pillow
```

#### Usage
```bash
python resize.py
# Enter path of the Image: <your_folder_path>
```

---

### 2. 🧩 Sudoku Solver (`suduko.py`)

An advanced Sudoku solver that accepts input as a **2D array** or an **image file**. It uses bitmasking-based backtracking for fast solving and Tesseract OCR + OpenCV for image-based digit recognition.

#### Features
- Accepts a 9×9 Sudoku grid as a Python list or an image path
- Detects and extracts Sudoku grid from images using OpenCV
- Recognizes digits using Tesseract OCR (with multiple PSM modes for accuracy)
- Solves using an optimized backtracking algorithm with **MRV (Minimum Remaining Values)** heuristic
- Validates input grid for conflicts before solving
- Pretty-prints the original and solved puzzle in the terminal

#### Requirements
```
opencv-python
numpy
pytesseract
Tesseract-OCR (installed separately — https://github.com/UB-Mannheim/tesseract/wiki)
```

> **Note:** Update the Tesseract executable path in the script if it differs from `C:/Program Files/Tesseract-OCR/tesseract.exe`.

#### Usage
```bash
python suduko.py

# For array input:
# Enter Sudoku array or image path: [[5,3,0,...], ...]

# For image input:
# Enter Sudoku array or image path: path/to/sudoku_image.jpg
```

#### Example Output
```
Array input detected!

Original Sudoku:
-------------------------
5 3 0 | 0 7 0 | 0 0 0
...
-------------------------

Solving...

Solved Sudoku:
-------------------------
5 3 4 | 6 7 8 | 9 1 2
...
-------------------------
```

---

### 3. 🕐 Terminal Clock (`time.py`)

A live ASCII art clock that displays the current time (`HH:MM:SS`) in the terminal, refreshing every second.

#### Features
- Renders large ASCII digit art for the current time
- Updates every second with terminal screen clearing (no flicker)
- Runs continuously until manually stopped (`Ctrl+C`)

#### Requirements
No external libraries — uses only Python built-ins (`time`, `datetime`).

#### Usage
```bash
python time.py
```

#### Example Output
```
#####  #####  #  #####  #####  #####  #####
#   #    #    #  #   #    #      #    #   #
#   #    #    #  #####    #      #    #####
#   #    #    #      #    #      #        #
#####    #    #  #####  #####  #####  #####
```

---

### 4. 💸 Expense Tracker (`expenseTracker.py`)

A multi-day expense tracker with live bar and line chart visualization using Matplotlib.

#### Features
- Add multiple expense entries per day interactively
- Track expenses across multiple days
- Visualizes daily totals with both a **line chart** and **bar chart**

#### Requirements
```
matplotlib
```

#### Usage
```bash
python expenseTracker.py
```

---

### 5. 🔒 Password Encryptor (`passwordEncrypt.py`)

A simple substitution-cipher-based text encryptor and decryptor using a randomly shuffled character key.

#### Features
- Encrypts any input text using a random character-mapping cipher
- Decrypts the encrypted text back to the original in the same session
- Uses all printable ASCII characters (letters, digits, punctuation, space)

#### Requirements
No external libraries — uses only Python built-ins (`random`, `string`).

#### Usage
```bash
python passwordEncrypt.py
# Enter a message to encrypt: hello world
# Enter a message to Decrypt: <encrypted_text>
```

---

### 6. 📱 QR Code Generator (`qr.py`)

A minimal QR code generator that converts any URL or text into a `.png` QR image.

#### Features
- Takes any URL or text as input
- Generates and saves the QR code as `qrcode.png`

#### Requirements
```
qrcode
```

#### Usage
```bash
python qr.py
# Enter the URL: https://example.com
```

---

### 7. 🌦️ Weather App (`weather.py`)

A Tkinter GUI weather application that fetches real-time weather data via the **OpenWeatherMap API** and displays weather-condition images.

#### Features
- Enter any city name to get live weather
- Displays temperature (°C), humidity, weather description, and wind speed
- Shows contextual weather images based on temperature ranges (Freeze / Chill / Rainy / Mild / Hot / Very Hot)

#### Requirements
```
requests
Pillow
tkinter (built-in with Python)
OpenWeatherMap API key
```

> **Note:** Replace `"ADD YOUR API KEY"` in the script with your [OpenWeatherMap API key](https://openweathermap.org/api). Also place the weather images (`freeze.png`, `chill.png`, `rain.png`, `mild.png`, `warm.jpg`, `hot.png`) in the same directory.

#### Usage
```bash
python weather.py
```

---

### 8. 🛡️ CipherLab (`Cipher_Lab/main.py`)

A modern, beginner-friendly cybersecurity learning and experimentation desktop application built with **PyQt6**, **MySQL**, and Python's **cryptography** library.

#### Features
- **Dashboard** with live MySQL statistics, recent activity feed, and quick-access tools
- **Classical Encryption:** Caesar Cipher and Vigenère Cipher (educational only)
- **Modern Encryption:** Authenticated **AES-256-GCM** text encryption/decryption with random nonces
- **Hash Generator:** **SHA-256** and **SHA-512** with constant-time hash verification
- **Digital Signatures:** **RSA-2048** key generation, **RSA-PSS + SHA-256** signing, and VALID/INVALID verification
- **File Encryption:** AES-256-GCM `.clab` file encryption and decryption without overwriting originals
- **Learning Centre:** 13 beginner-friendly cryptography lessons with MySQL progress tracking
- **Activity History:** Privacy-safe MySQL activity log (never stores secrets, keys, or user messages)
- **Settings:** Configure MySQL connection locally in `db_config.json` (excluded from Git)

#### Requirements
```
PyQt6
cryptography
mysql-connector-python
pyinstaller (optional, for building .exe)
```

> **Note:** See [`Cipher_Lab/README.md`](Cipher_Lab/README.md) for full setup and packaging instructions.

#### Usage
```bash
cd Cipher_Lab
python main.py
```

---

## ⚙️ Installation

1. Clone the repository:
   ```bash
   git clone https://github.com/tharshankarthick/Python-Projects.git
   cd Python-Projects
   ```

2. Install dependencies:
   ```bash
   pip install Pillow opencv-python numpy pytesseract qrcode matplotlib requests
   ```

3. For the Sudoku solver, install [Tesseract OCR](https://github.com/UB-Mannheim/tesseract/wiki) separately.

---

## 🛠️ Tech Stack

| Project | Libraries Used |
|--------|----------------|
| `resize.py` | `Pillow (PIL)`, `os` |
| `suduko.py` | `opencv-python`, `numpy`, `pytesseract`, `ast`, `os` |
| `time.py` | `time`, `datetime` (built-in) |
| `expenseTracker.py` | `matplotlib` |
| `passwordEncrypt.py` | `random`, `string` (built-in) |
| `qr.py` | `qrcode` |
| `weather.py` | `requests`, `Pillow`, `tkinter` |
| `Cipher_Lab/main.py` | `PyQt6`, `cryptography`, `mysql-connector-python`, `hashlib` |

---

## 👤 Author

**Tharshan Karthick**  
GitHub: [@tharshankarthick](https://github.com/tharshankarthick)
