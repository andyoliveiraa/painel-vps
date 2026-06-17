import subprocess
import os
import psutil
from sqlalchemy.orm import Session
from models import App
from database import SessionLocal

APPS_DIR = os.path.join(os.getcwd(), "apps")

def get_app_dir(app_name: str) -> str:
    path = os.path.join(APPS_DIR, app_name)
    os.makedirs(path, exist_ok=True)
    return path

def get_app_log_file(app_name: str) -> str:
    return os.path.join(get_app_dir(app_name), "app.log")

def is_process_running(pid: int) -> bool:
    if pid is None:
        return False
    try:
        p = psutil.Process(pid)
        return p.is_running() and p.status() != psutil.STATUS_ZOMBIE
    except psutil.NoSuchProcess:
        return False

def start_app(app_id: int):
    db: Session = SessionLocal()
    app = db.query(App).filter(App.id == app_id).first()
    if not app:
        db.close()
        return False

    if is_process_running(app.pid):
        app.is_running = True
        db.commit()
        db.close()
        return True

    app_dir = get_app_dir(app.name)
    log_file = get_app_log_file(app.name)
    
    cmd = []
    if "python" in app.app_type:
        cmd = ["python", app.main_file]
    elif "node" in app.app_type:
        cmd = ["node", app.main_file]

    if not cmd:
        db.close()
        return False

    with open(log_file, "a") as f:
        # Create environment with PORT if it's a web app
        env = os.environ.copy()
        if app.port:
            env["PORT"] = str(app.port)
            
        process = subprocess.Popen(
            cmd,
            cwd=app_dir,
            stdout=f,
            stderr=subprocess.STDOUT,
            env=env,
            creationflags=subprocess.CREATE_NEW_PROCESS_GROUP if os.name == 'nt' else 0
        )
    
    app.pid = process.pid
    app.is_running = True
    db.commit()
    db.close()
    return True

def stop_app(app_id: int):
    db: Session = SessionLocal()
    app = db.query(App).filter(App.id == app_id).first()
    if not app or not app.pid:
        db.close()
        return False

    try:
        p = psutil.Process(app.pid)
        p.terminate()
        p.wait(timeout=3)
    except (psutil.NoSuchProcess, psutil.TimeoutExpired):
        try:
            if os.name == 'nt':
                os.kill(app.pid, 9) # SIGKILL equivalent on windows? Not exactly but os.kill handles it. 
                # actually on windows it's better to use taskkill
                subprocess.run(["taskkill", "/F", "/T", "/PID", str(app.pid)], capture_output=True)
            else:
                os.kill(app.pid, 9)
        except Exception:
            pass

    app.is_running = False
    app.pid = None
    db.commit()
    db.close()
    return True

def get_app_logs(app_name: str, lines=50) -> str:
    log_file = get_app_log_file(app_name)
    if not os.path.exists(log_file):
        return "No logs available."
    try:
        with open(log_file, "r", encoding="utf-8") as f:
            content = f.readlines()
            return "".join(content[-lines:])
    except Exception as e:
        return f"Error reading logs: {e}"
