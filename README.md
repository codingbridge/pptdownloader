# Auto PPT Downloader

A Python script that automatically finds, downloads, and opens the latest PowerPoint presentation from a specific Google Drive folder based on keywords.

## The Challenge & Solution

As a church media team, we need to download weekly presentation slides from Google Drive and display them on the screen.

Previously, this was a tedious, manual process: 
1. Open a browser and log in to Google Drive.
2. Navigate through folders to find the right directory.
3. Search for and select the correct presentation file.
4. Download the file to a local folder.
5. Close the browser, navigate to the local folder, and double-click to open it.

**The Solution:** Using Python and the Google Drive API, we've automated this entire workflow. Now, a single click automatically finds the latest presentation, downloads it, and opens it directly on the screen—saving valuable time and eliminating manual errors before the service!

## Features

- **Google Drive Integration**: Authenticates and connects securely to Google Drive via the official API.
- **Smart Search**: Finds the most recently modified `.pptx` file in a specified folder that matches your given keywords.
- **Auto-Download & Open**: Downloads the file to your local machine and automatically opens it using your system's default presentation viewer.
- **Cross-Platform**: Supports Windows, macOS, and Linux for automatically opening the downloaded file.

## Prerequisites

- Python 3.6 or higher
- A Google Cloud Platform project with the **Google Drive API** enabled.
- OAuth 2.0 Client ID credentials.

## Setup Instructions

1. **Install Dependencies**
   Install the required Google API Python libraries by running:
   ```bash
   pip install google-api-python-client google-auth-httplib2 google-auth-oauthlib
   ```

2. **Add Your Credentials**
   - Go to your Google Cloud Console.
   - Enable the Google Drive API.
   - Create OAuth 2.0 Client ID credentials (choose "Desktop app").
   - Download the JSON file, rename it to `credentials.json`, and place it in the root directory of this project.

3. **Configure the Script**
   Open `auto_download_ppt.py` and modify the following variables to suit your needs:
   - `KEYWORDS` (Line 18): The keywords the script should look for in the file name.
   - `DOWNLOAD_FOLDER` (Line 19): The local path where the presentations should be saved.
   - `FOLDER_ID` (Line 46): The ID of the specific Google Drive folder you want to search. You can find this in the URL when viewing the folder in your browser.

## Usage

You can run the script directly using Python:
```bash
python auto_download_ppt.py
```

Alternatively, you can use the provided shortcut scripts:
- **macOS/Linux**: Run `./run_ppt.command`
- **Windows**: Run `run_ppt_windows_bat` (make sure to rename it to `.bat` if necessary)

### First Run Authentication
The very first time you run the script, a browser window will open asking you to log in to your Google Account and grant read permissions to your Google Drive. 
Once approved, a `token.pickle` file will be generated in your project folder, allowing the script to authenticate automatically on future runs without opening the browser.

## Note
Ensure your `.gitignore` is properly configured (which should exclude `credentials.json` and `token.pickle`) before pushing to any public repository to keep your Google Drive access secure.
