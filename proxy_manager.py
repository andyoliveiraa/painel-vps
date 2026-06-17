import os
from sqlalchemy.orm import Session
from models import App, Settings
from database import SessionLocal

CADDYFILE_PATH = os.path.join(os.getcwd(), "Caddyfile")

def generate_caddyfile():
    db: Session = SessionLocal()
    settings = db.query(Settings).first()
    apps = db.query(App).filter(App.port != None).all()
    
    if not settings or not settings.base_domain:
        db.close()
        return False

    base_domain = settings.base_domain
    
    caddy_config = ""
    # Optional global settings can go here

    for app in apps:
        if app.subdomain:
            domain = f"{app.subdomain}.{base_domain}"
            caddy_config += f"{domain} {{\n"
            caddy_config += f"    reverse_proxy localhost:{app.port}\n"
            caddy_config += f"}}\n\n"

    with open(CADDYFILE_PATH, "w", encoding="utf-8") as f:
        f.write(caddy_config)

    db.close()
    return True

def reload_caddy():
    generate_caddyfile()
    # Assuming Caddy is in PATH or running as a service
    # We use os.system or subprocess to reload it
    # On Windows, if running via command line, this might need an API call or `caddy reload`
    os.system("caddy reload --config Caddyfile")
