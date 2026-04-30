import os
import io
import pickle
import subprocess
from datetime import datetime
import platform

from googleapiclient.discovery import build
from googleapiclient.http import MediaIoBaseDownload
from google_auth_oauthlib.flow import InstalledAppFlow
from google.auth.transport.requests import Request

# ======================
# 配置区（你只需要改这里）
# ======================
SCOPES = ['https://www.googleapis.com/auth/drive.readonly']

KEYWORDS = ["chin","pptx"]   # 🔥 你的关键词
DOWNLOAD_FOLDER = r"/Users/yongyiwang/Projects/pptdownloader/WeeklyPPT"    # 下载目录

# ======================
# 认证
# ======================
def authenticate():
    creds = None

    if os.path.exists('token.pickle'):
        with open('token.pickle', 'rb') as f:
            creds = pickle.load(f)

    if not creds or not creds.valid:
        flow = InstalledAppFlow.from_client_secrets_file(
            'credentials.json', SCOPES)
        creds = flow.run_local_server(port=0)

        with open('token.pickle', 'wb') as f:
            pickle.dump(creds, f)

    return creds


# ======================
# 找最新文件
# ======================
def find_latest_file(service):
    FOLDER_ID = "1KOApbFcXt-k2I3DoPz44uumle_Lfld6Q"

    query = f"'{FOLDER_ID}' in parents"

    for kw in KEYWORDS:
        query += f" and name contains '{kw}'"

    query += " and mimeType='application/vnd.openxmlformats-officedocument.presentationml.presentation'"

    results = service.files().list(
        q=query,
        orderBy="modifiedTime desc",
        pageSize=1,
        fields="files(id, name, modifiedTime)"
    ).execute()

    files = results.get('files', [])

    if not files:
        print("❌ 没找到文件")
        return None

    file = files[0]
    print(f"✅ 找到: {file['name']}")

    return file
    
# ======================
# 下载文件
# ======================
def download_file(service, file):
    if not os.path.exists(DOWNLOAD_FOLDER):
        os.makedirs(DOWNLOAD_FOLDER)

    file_path = os.path.join(DOWNLOAD_FOLDER, file['name'])

    request = service.files().get_media(fileId=file['id'])
    fh = io.FileIO(file_path, 'wb')
    downloader = MediaIoBaseDownload(fh, request)

    done = False
    while not done:
        status, done = downloader.next_chunk()
        print(f"⬇️ 下载中: {int(status.progress() * 100)}%")

    print(f"✅ 下载完成: {file_path}")
    return file_path


# ======================
# 打开 PowerPoint
# ======================

def open_ppt(file_path):
    system = platform.system()

    if system == "Windows":
        subprocess.Popen(['start', file_path], shell=True)
    elif system == "Darwin":  # macOS
        subprocess.Popen(['open', file_path])
    else:  # Linux
        subprocess.Popen(['xdg-open', file_path])


# ======================
# 主流程
# ======================
def main():
    creds = authenticate()
    service = build('drive', 'v3', credentials=creds)

    file = find_latest_file(service)
    if not file:
        return

    path = download_file(service, file)
    open_ppt(path)


if __name__ == '__main__':
    main()