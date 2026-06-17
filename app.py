import os
import json
import subprocess
import platform
import time
import uuid
import bcrypt
from datetime import datetime
from flask import Flask, render_template_string, request, redirect, url_for, session, flash, send_from_directory
from werkzeug.security import generate_password_hash, check_password_hash

app = Flask(__name__)
# Change this to a random secret key in production
app.secret_key = 'super_secret_key'

USERS_FILE = 'users.json'

def load_users():
    if not os.path.exists(USERS_FILE):
        # Create a default user: admin / admin
        default_users = {'admin': generate_password_hash('admin')}
        with open(USERS_FILE, 'w') as f:
            json.dump(default_users, f)
        return default_users
    with open(USERS_FILE, 'r') as f:
        return json.load(f)

def activate_window(title_substring):
    if platform.system() != 'Windows':
        return False
    
    try:
        import pygetwindow as gw
        import ctypes
        user32 = ctypes.windll.user32
        
        for win in gw.getAllWindows():
            if title_substring.lower() in win.title.lower():
                try:
                    hwnd = win._hWnd
                    
                    # Trick 1: Simulate ALT key press to bypass Windows Foreground Lock Timeout
                    user32.keybd_event(0x12, 0, 0, 0) # ALT down
                    user32.SetForegroundWindow(hwnd)
                    user32.keybd_event(0x12, 0, 2, 0) # ALT up
                    
                    # Trick 2: Briefly make it TOPMOST to pull it over full-screen PowerPoint
                    # SWP_NOSIZE = 1, SWP_NOMOVE = 2
                    user32.SetWindowPos(hwnd, -1, 0, 0, 0, 0, 3) # HWND_TOPMOST
                    user32.SetWindowPos(hwnd, -2, 0, 0, 0, 0, 3) # HWND_NOTOPMOST
                    
                    # Restore and show
                    user32.ShowWindow(hwnd, 5) # SW_SHOW
                except Exception as e:
                    print(f"Error activating window: {e}")
                return True
    except ImportError:
        print("pygetwindow is not installed. Run: pip install pygetwindow")
    return False

LOGIN_HTML = '''
<!DOCTYPE html>
<html>
<head>
    <title>Login</title>
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <style>
        body { font-family: Arial, sans-serif; text-align: center; margin: 0; padding: 20px; background: #f0f0f0; }
        form { max-width: 300px; margin: 50px auto; background: white; padding: 20px; border-radius: 10px; box-shadow: 0 0 10px rgba(0,0,0,0.1); }
        input[type="text"], input[type="password"] { width: 100%; padding: 10px; margin: 10px 0; box-sizing: border-box; font-size: 16px; }
        input[type="submit"] { width: 100%; padding: 10px; background: #007bff; color: white; border: none; border-radius: 5px; cursor: pointer; font-size: 18px; margin-top: 10px; }
        .flash { color: red; margin-bottom: 10px; }
    </style>
</head>
<body>
    <form method="POST">
        <h2>Remote Control Login</h2>
        {% with messages = get_flashed_messages() %}
          {% if messages %}
            {% for message in messages %}
              <div class="flash">{{ message }}</div>
            {% endfor %}
          {% endif %}
        {% endwith %}
        <input type="text" name="username" placeholder="Username" required autocomplete="off">
        <input type="password" name="password" placeholder="Password" required>
        <input type="submit" value="Login">
    </form>
</body>
</html>
'''

INDEX_HTML = '''
<!DOCTYPE html>
<html>
<head>
    <title>Remote Control</title>
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <style>
        body { font-family: Arial, sans-serif; text-align: center; margin: 0; padding: 20px; background: #f4f4f9; }
        h1 { color: #333; }
        .btn-container { max-width: 400px; margin: 0 auto; }
        .btn { display: block; width: 100%; margin: 15px 0; padding: 25px; font-size: 22px; font-weight: bold; color: white; border: none; border-radius: 12px; cursor: pointer; box-shadow: 0 4px 6px rgba(0,0,0,0.1); transition: transform 0.1s; }
        .btn:active { transform: scale(0.98); }
        .btn-ppt { background: #d9534f; }
        .btn-ppt:hover { background: #c9302c; }
        .btn-hymn { background: #5cb85c; }
        .btn-hymn:hover { background: #449d44; }
        .btn-goto-ppt { background: #f0ad4e; }
        .btn-goto-ppt:hover { background: #ec971f; }

        #status { margin-top: 20px; font-size: 18px; color: #555; height: 30px; }
        .logout { margin-top: 30px; display: inline-block; color: #007bff; text-decoration: none; }
    </style>
</head>
<body>
    <h1>Control Panel</h1>
    <div class="btn-container">
        <button class="btn btn-ppt" onclick="sendAction('download_ppt')">Download PPT</button>
        <button class="btn btn-hymn" onclick="sendAction('display_hymn')">Display Hymn</button>
        <button class="btn btn-goto-ppt" onclick="sendAction('goto_ppt')">Goto PPT</button>
    </div>
    <div id="status"></div>
    <a href="{{ url_for('logout') }}" class="logout">Logout</a>

    <script>
        function sendAction(action) {
            const statusDiv = document.getElementById('status');
            statusDiv.innerText = 'Sending command...';
            statusDiv.style.color = '#333';
            
            fetch('/action/' + action)
                .then(response => {
                    if(response.redirected) {
                        window.location.href = response.url;
                        return;
                    }
                    return response.text().then(text => ({status: response.status, text: text}));
                })
                .then(data => {
                    if(data) {
                        statusDiv.innerText = data.text;
                        if(data.status !== 200) {
                            statusDiv.style.color = 'red';
                        }
                        setTimeout(() => { statusDiv.innerText = ''; }, 3000);
                    }
                })
                .catch(err => {
                    statusDiv.innerText = 'Error: ' + err;
                    statusDiv.style.color = 'red';
                });
        }
    </script>
</body>
</html>
'''

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        users = load_users()
        
        if username in users and check_password_hash(users[username], password):
            session['user'] = username
            return redirect(url_for('index'))
        else:
            flash('Invalid username or password')
            
    return render_template_string(LOGIN_HTML)

@app.route('/logout')
def logout():
    session.pop('user', None)
    return redirect(url_for('login'))

@app.route('/')
def index():
    if 'user' not in session:
        return redirect(url_for('login'))
    return render_template_string(INDEX_HTML)

@app.route('/action/<action_name>')
def action(action_name):
    if 'user' not in session:
        return redirect(url_for('login'))
    
    if action_name == 'download_ppt':
        # Assuming auto_download_ppt.py is located at ../pptdownloader/auto_download_ppt.py
        # Adjust this path if your directory structure is different.
        script_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'pptdownloader'))
        script_path = os.path.join(script_dir, 'auto_download_ppt.py')
        
        if os.path.exists(script_path):
            try:
                # Run the python script asynchronously
                if platform.system() == 'Windows':
                    subprocess.Popen(['python', script_path], cwd=script_dir, shell=True)
                else:
                    subprocess.Popen(['python3', script_path], cwd=script_dir)
                return 'Started downloading and opening PPT...', 200
            except Exception as e:
                return f'Failed to run script: {e}', 500
        else:
            return f'Script not found at {script_path}', 404

    elif action_name == 'display_hymn':
        try:
            # Check if it's already open and just switch to it
            success = activate_window('tca.to/newhymn') or activate_window('display.html') or activate_window('Chrome')
            if success:
                return 'Switched to existing Hymn Display', 200
            # If not found, open a new one
            url = "http://localhost:5050/hymn/display.html"
            if platform.system() == 'Windows':
                # Open Chrome in Kiosk (fullscreen) mode
                subprocess.Popen(f'start chrome --kiosk "{url}"', shell=True)
            elif platform.system() == 'Darwin':
                subprocess.Popen(['open', '-a', 'Google Chrome', '--args', '--kiosk', url])
            else:
                import webbrowser
                webbrowser.open(url)
            return 'Opened new Hymn Display', 200
        except Exception as e:
            return f'Failed to open browser: {e}', 500

    elif action_name == 'goto_ppt':
        # Safely bring PowerPoint Slideshow to front without restarting it
        if platform.system() == 'Windows':
            import ctypes
            user32 = ctypes.windll.user32
            # "screenClass" is the internal window class name for PowerPoint Slideshows
            hwnd = user32.FindWindowW("screenClass", None)
            if hwnd:
                user32.ShowWindow(hwnd, 9) # SW_RESTORE
                user32.SetForegroundWindow(hwnd)
                return 'Switched to PowerPoint Slideshow', 200
                
            # Fallback if screenClass isn't found (e.g. not in slideshow mode yet)
            try:
                import pygetwindow as gw
                for title in gw.getAllTitles():
                    t = title.lower()
                    if 'powerpoint' in t or '幻灯片' in t or 'slide show' in t:
                        win = gw.getWindowsWithTitle(title)[0]
                        win.restore()
                        win.activate()
                        return 'Switched to PowerPoint Editor', 200
            except:
                pass
                
        elif platform.system() == 'Darwin': # macOS
            subprocess.Popen(['osascript', '-e', 'tell application "Microsoft PowerPoint" to activate'])
            return 'Switched to PowerPoint', 200
            
        return 'Could not find an active PowerPoint window', 404
        
    return 'Unknown action', 400

# ==========================================
# hymn Hosting Endpoints
# ==========================================
NEWHYMN_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'hymn'))

def verify_php_password(password, hashed_password):
    try:
        if hashed_password.startswith('$2y$'):
            hashed_password = '$2b$' + hashed_password[4:]
        return bcrypt.checkpw(password.encode('utf-8'), hashed_password.encode('utf-8'))
    except Exception:
        return False

# @app.route('/newhymn/authenticate.php', methods=['POST'])
# def newhymn_authenticate():
#     email = request.form.get('email', '')
#     password = request.form.get('password', '')
    
#     if not email or not password:
#         time.sleep(0.25)
#         return "Invalid email or password"
        
#     users_file = os.path.join(NEWHYMN_DIR, 'users.json')
#     if not os.path.exists(users_file):
#         return "System configuration error"
        
#     try:
#         with open(users_file, 'r') as f:
#             users = json.load(f)
#     except Exception:
#         users = []
        
#     authenticated = False
#     if isinstance(users, list):
#         for user in users:
#             if user.get('email') == email and verify_php_password(password, user.get('password', '')):
#                 authenticated = True
#                 break
                
#     if authenticated:
#         session['newhymn_logged_in'] = True
#         session['newhymn_email'] = email
#         session['newhymn_session_id'] = str(uuid.uuid4())
#         return "OK"
#     else:
#         time.sleep(0.5)
#         return "Invalid email or password"

# @app.route('/newhymn/lock.php', methods=['GET', 'POST'])
# def newhymn_lock():
#     if not session.get('newhymn_logged_in'):
#         return "Unauthorized", 401
        
#     if 'newhymn_session_id' not in session:
#         session['newhymn_session_id'] = str(uuid.uuid4())
        
#     lock_file = os.path.join(NEWHYMN_DIR, 'lock.json')
#     if os.path.exists(lock_file):
#         try:
#             with open(lock_file, 'r') as f:
#                 lock = json.load(f)
#             if lock.get('session_id') != session['newhymn_session_id']:
#                 if lock.get('email') == session.get('newhymn_email'):
#                     return f"OK:{lock.get('token')}"
#                 else:
#                     return f"LOCKED{lock.get('session_id')}"
#         except Exception:
#             pass
            
#     token = "lock_" + str(uuid.uuid4())
#     lock_data = {
#         'token': token,
#         'session_id': session['newhymn_session_id'],
#         'email': session.get('newhymn_email'),
#         'time': int(time.time())
#     }
#     with open(lock_file, 'w') as f:
#         json.dump(lock_data, f, indent=4)
        
#     return f"OK:{token}"

# @app.route('/newhymn/unlock.php', methods=['POST'])
# def newhymn_unlock():
#     token = request.form.get('token', '')
#     lock_file = os.path.join(NEWHYMN_DIR, 'lock.json')
    
#     if os.path.exists(lock_file):
#         try:
#             with open(lock_file, 'r') as f:
#                 lock = json.load(f)
#             if (token and lock.get('token') == token) or lock.get('session_id') == session.get('newhymn_session_id'):
#                 os.remove(lock_file)
#         except Exception:
#             pass
            
#     session.pop('newhymn_logged_in', None)
#     session.pop('newhymn_email', None)
#     session.pop('newhymn_session_id', None)
#     return "OK"

@app.route('/hymn/set.php', methods=['POST'])
def hymn_set():
    num = request.form.get('num', '')
    with open(os.path.join(NEWHYMN_DIR, 'displaynum.txt'), 'w') as f:
        f.write(num)
        
    history_file = os.path.join(NEWHYMN_DIR, 'history.json')
    if os.path.exists(history_file):
        mtime = os.path.getmtime(history_file)
        if datetime.fromtimestamp(mtime).strftime('%Y-%m-%d') != datetime.now().strftime('%Y-%m-%d'):
            with open(history_file, 'w') as f:
                json.dump([], f)
                
    try:
        with open(history_file, 'r') as f:
            history = json.load(f)
        if not isinstance(history, list):
            history = []
    except Exception:
        history = []
        
    history.insert(0, {'num': num, 'time': datetime.now().strftime('%H:%M:%S')})
    history = history[:10]
    with open(history_file, 'w') as f:
        json.dump(history, f)
        
    return "OK"

@app.route('/hymn/scroll.php', methods=['POST'])
def hymn_scroll():
    direction = request.form.get('direction', '')
    cmd = {
        'cmd': direction,
        'id': int(time.time() * 1000)
    }
    with open(os.path.join(NEWHYMN_DIR, 'scroll.txt'), 'w') as f:
        json.dump(cmd, f)
        
    return "OK"

# @app.route('/newhymn/keepalive.php', methods=['GET', 'POST'])
# def newhymn_keepalive():
#     if session.get('newhymn_email'):
#         return "OK"
#     return "Session expired"

@app.route('/hymn/<path:filename>')
def serve_newhymn_static(filename):
    if filename.endswith('.php') or filename == 'users.json':
        return "Unauthorized", 401
    return send_from_directory(NEWHYMN_DIR, filename)

@app.route('/hymn/')
def serve_newhymn_index():
    return send_from_directory(NEWHYMN_DIR, 'main.html')

if __name__ == '__main__':
    # Run the Flask app on all interfaces so the iPad can connect via IP address
    app.run(host='0.0.0.0', port=5050, debug=False)
