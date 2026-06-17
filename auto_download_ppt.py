from PIL import GimpGradientFile
import shutil
import os
import io
import pickle
import subprocess
import re
from datetime import datetime
import platform

from googleapiclient.discovery import build
from googleapiclient.http import MediaIoBaseDownload
from google_auth_oauthlib.flow import InstalledAppFlow
from google.auth.transport.requests import Request

import webbrowser
import time 
import pyautogui
import fitz  # PyMuPDF
from pptx import Presentation
from pptx.util import Inches

# ======================
# 配置区（你只需要改这里）
# ======================
SCOPES = ['https://www.googleapis.com/auth/drive.readonly']

KEYWORDS = ["chin","chinese"]   # 🔥 你的关键词
DOWNLOAD_FOLDER = r"/Users/yongyiwang/Projects/pptdownloader/WeeklyPPT"    # 下载目录

def normalize_filename(filename):
    """
    Remove spaces and non-English characters from the filename.
    Keeps only alphanumeric characters and the extension.
    """
    name, ext = os.path.splitext(filename)
    # Remove everything except a-z, A-Z, 0-9
    name = re.sub(r'[^a-zA-Z0-9]', '', name)
    if not name:
        name = "downloaded_file"
    return name + ext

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
def find_latest_pdf_file(service):
    return find_latest_file(service, mime_type='application/pdf')


def find_latest_pptx_file(service):
    return find_latest_file(service, mime_type='application/vnd.openxmlformats-officedocument.presentationml.presentation')


def find_latest_file(service, mime_type):
    FOLDER_ID = "1KOApbFcXt-k2I3DoPz44uumle_Lfld6Q"

    query = f"'{FOLDER_ID}' in parents and mimeType='{mime_type}'"

    if KEYWORDS:
        kw_filter = " or ".join([f"name contains '{kw}'" for kw in KEYWORDS])
        query += f" and ({kw_filter})"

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
def get_file_by_name(service, name):
    FOLDER_ID = "1KOApbFcXt-k2I3DoPz44uumle_Lfld6Q"

    query = f"'{FOLDER_ID}' in parents and name = '{name}'"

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

def download_html_file(service, file):
    if not os.path.exists(DOWNLOAD_FOLDER):
        os.makedirs(DOWNLOAD_FOLDER)

    file_path = os.path.join(DOWNLOAD_FOLDER, file['name'])
    request = service.files().get_media(fileId=file['id'])
    
    # Use 'with' to ensure the file handle is closed before renaming
    with io.FileIO(file_path, 'wb') as fh:
        downloader = MediaIoBaseDownload(fh, request)
        done = False
        while not done:
            status, done = downloader.next_chunk()
            print(f"⬇️ 下载中: {int(status.progress() * 100)}%")

    print(f"✅ 下载完成: {file_path}")

    #copy files to ./hymn/lyrics
    target_path = "./hymn/lyrics/" + file['name']
    shutil.copy(file_path, target_path)
    print(f"✅ 复制到: {target_path}")
        
    return file_path

def download_file(service, file):
    if not os.path.exists(DOWNLOAD_FOLDER):
        os.makedirs(DOWNLOAD_FOLDER)

    file_path = os.path.join(DOWNLOAD_FOLDER, file['name'])
    request = service.files().get_media(fileId=file['id'])
    
    # Use 'with' to ensure the file handle is closed before renaming
    with io.FileIO(file_path, 'wb') as fh:
        downloader = MediaIoBaseDownload(fh, request)
        done = False
        while not done:
            status, done = downloader.next_chunk()
            print(f"⬇️ 下载中: {int(status.progress() * 100)}%")

    print(f"✅ 下载完成: {file_path}")

    # Normalize ONLY the filename part, not the entire path
    dir_name = os.path.dirname(file_path)
    old_name = os.path.basename(file_path)
    new_name = normalize_filename(old_name)
    new_file_path = os.path.join(dir_name, new_name)

    if file_path != new_file_path:
        if os.path.exists(new_file_path):
            os.remove(new_file_path)
        os.rename(file_path, new_file_path)
        print(f"✅ 重命名为: {new_file_path}")
        return new_file_path
        
    return file_path


# ======================
# 打开 PowerPoint
# ======================

def open_ppt(file_path):
    system = platform.system()

    if system == "Windows":
        subprocess.Popen(['start powerpnt /s ', file_path], shell=True)
    elif system == "Darwin":  # macOS
        subprocess.Popen(['open', file_path])
    else:  # Linux
        subprocess.Popen(['xdg-open', file_path])

def open_chrome(url):
    webbrowser.open(url)
    time.sleep(2)
    pyautogui.press('f11')

def convert_pdf_to_pptx(pdf_path):
    print(f"🔄 正在将 PDF 转换为 PPTX: {pdf_path}")
    pptx_path = pdf_path.rsplit('.', 1)[0] + '.pptx'
    
    doc = fitz.open(pdf_path)
    prs = Presentation()
    
    if len(doc) > 0:
        # 尝试匹配第一页的比例
        page_rect = doc[0].rect
        prs.slide_width = Inches(page_rect.width / 72)
        prs.slide_height = Inches(page_rect.height / 72)
    
    for page in doc:
        # 将 PDF 页面渲染为图片 (使用 2 倍缩放提高清晰度)
        pix = page.get_pixmap(matrix=fitz.Matrix(2, 2))
        img_data = pix.tobytes("png")
        img_stream = io.BytesIO(img_data)
        
        # 添加空白布局的幻灯片
        # layout 6 通常是空白布局
        slide_layout = prs.slide_layouts[6] 
        slide = prs.slides.add_slide(slide_layout)
        
        # 将图片添加到幻灯片并铺满
        slide.shapes.add_picture(img_stream, 0, 0, width=prs.slide_width, height=prs.slide_height)
        
    prs.save(pptx_path)
    doc.close()
    print(f"✅ 转换完成: {pptx_path}")
    return pptx_path

# ======================
# 主流程
# ======================
def main():
    creds = authenticate()
    service = build('drive', 'v3', credentials=creds)
        
    file = get_file_by_name(service, "hymn902.html")
    download_html_file(service, file)
    file = get_file_by_name(service, "hymn905.html")
    download_html_file(service, file)

    # 1. 优先尝试查找 PPTX
    file = find_latest_pptx_file(service)
    if file:
        path = download_file(service, file)

    else:
        # 2. 如果没有 PPTX，则查找 PDF 并转换
        print("ℹ️ 未找到 PPTX，正在查找 PDF...")
        file = find_latest_pdf_file(service)
        if file:
            pdf_path = download_file(service, file)
            path = convert_pdf_to_pptx(pdf_path)
        else:
            print("❌ 既没找到 PPTX 也没找到 PDF")
            return

    # 3. 打开文件
    if path and os.path.exists(path):
        open_ppt(path)
    else:
        print("❌ 文件路径无效")
        return

    # time.sleep(3)
    # open_chrome("https://tca.to/newhymn/display.html")


if __name__ == '__main__':
    main()