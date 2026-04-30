#!/bin/bash

cd /Users/yongyiwang/Projects/pptdownloader

# 如果你有 virtualenv，可以加这一行
source venv/bin/activate

python3 auto_download_ppt.py

echo "Done. Press any key to exit..."
read