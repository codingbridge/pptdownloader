# Auto PPT Downloader

A Python-based automation tool that retrieves and opens the latest PowerPoint presentation from a specified Google Drive folder based on defined keywords.

Designed for real-world usage in church media workflows, this project eliminates repetitive manual steps and ensures presentations are always ready on time.

---

## 🚀 Overview

This tool automates the process of locating, downloading, and opening weekly presentation slides stored in Google Drive.

Instead of manually navigating through folders and downloading files, a single command performs the entire workflow—reducing setup time and minimizing human error before services.

---

## ✨ Features

- **Google Drive Integration**  
  Secure authentication using the official Google Drive API (OAuth 2.0)

- **Smart File Selection**  
  Automatically identifies the most recently modified `.pptx` file matching specified keywords

- **Auto Download & Launch**  
  Downloads the file locally and opens it using the system's default application

- **Cross-Platform Support**  
  Works on macOS, Windows, and Linux

---

## 🧱 Tech Stack

- **Language:** Python 3
- **APIs:** Google Drive API
- **Auth:** OAuth 2.0
- **Libraries:**
  - google-api-python-client
  - google-auth-httplib2
  - google-auth-oauthlib

---

## 📁 Project Structure

```
.
├── auto_download_ppt.py     # Main script
├── run_ppt.command         # macOS/Linux shortcut script
├── run_ppt_windows.bat     # Windows shortcut script
├── credentials.json        # OAuth credentials (not committed)
├── token.pickle            # Stored auth token (generated)
└── README.md
```

---

## ⚙️ Setup

### 1. Install Dependencies

```bash
pip install google-api-python-client google-auth-httplib2 google-auth-oauthlib
```

---

### 2. Configure Google Drive API

1. Go to Google Cloud Console  
2. Enable **Google Drive API**  
3. Create OAuth 2.0 Client ID credentials (Desktop App)  
4. Download and rename the file to:

```
credentials.json
```

5. Place it in the project root directory

---

### 3. Configure Script

Edit `auto_download_ppt.py`:

- `KEYWORDS` → keywords to match file names  
- `DOWNLOAD_FOLDER` → local save path  
- `FOLDER_ID` → target Google Drive folder ID  

---

## ▶️ Usage

Run directly:

```bash
python auto_download_ppt.py
```

Or use shortcuts:

- macOS/Linux:
```bash
./run_ppt.command
```

- Windows:
```bash
run_ppt_windows.bat
```

---

## 🔐 First-Time Authentication

On first run:
- A browser window will open
- Log in to your Google account
- Grant Drive access permissions

After authentication:
- A `token.pickle` file will be created
- Future runs will not require login

---

## 🔒 Security Notes

- Do NOT commit:
  - `credentials.json`
  - `token.pickle`

- Add to `.gitignore`:

```
credentials.json
token.pickle
```

- This project is intended for **personal or internal use**  
- For production use, consider enhanced credential management

---

## 📈 Future Improvements

- Support multiple folders / fallback search
- Add CLI arguments instead of hardcoded config
- Logging and error handling improvements
- GUI version for non-technical users
- Integration with scheduling tools

---

## 🎯 Use Cases

- Church media teams
- Weekly presentation workflows
- Any repetitive file retrieval from Google Drive

---

## 🤝 Contributing

Contributions are welcome!  
Feel free to open issues or submit pull requests.

---

## 📄 License

MIT License (or your preferred license)


