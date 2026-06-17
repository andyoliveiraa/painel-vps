import os
import shutil
from fastapi import FastAPI, Request, Form, Depends, HTTPException, UploadFile, File
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session

from database import engine, Base, get_db
from models import App, Settings, AppType
from process_manager import start_app, stop_app, get_app_logs, get_app_dir
from proxy_manager import reload_caddy

Base.metadata.create_all(bind=engine)

app = FastAPI(title="VPS BOT Disc")

app.mount("/static", StaticFiles(directory="static"), name="static")
templates = Jinja2Templates(directory="templates")

def get_settings(db: Session):
    settings = db.query(Settings).first()
    if not settings:
        settings = Settings()
        db.add(settings)
        db.commit()
        db.refresh(settings)
    return settings

@app.get("/", response_class=HTMLResponse)
async def read_root(request: Request, db: Session = Depends(get_db)):
    settings = get_settings(db)
    if not settings.setup_complete:
        return RedirectResponse(url="/setup")
    
    apps = db.query(App).all()
    return templates.TemplateResponse(request=request, name="dashboard.html", context={"apps": apps, "settings": settings})

@app.get("/setup", response_class=HTMLResponse)
async def setup_get(request: Request, db: Session = Depends(get_db)):
    settings = get_settings(db)
    if settings.setup_complete:
        return RedirectResponse(url="/")
    return templates.TemplateResponse(request=request, name="setup.html")

@app.post("/setup")
async def setup_post(request: Request, base_domain: str = Form(...), admin_password: str = Form(...), db: Session = Depends(get_db)):
    settings = get_settings(db)
    settings.base_domain = base_domain
    settings.admin_password = admin_password
    settings.setup_complete = True
    db.commit()
    return RedirectResponse(url="/", status_code=303)

@app.post("/app/create")
async def create_app(
    request: Request,
    name: str = Form(...),
    subdomain: str = Form(...),
    app_type: str = Form(...),
    main_file: str = Form(...),
    port: int = Form(None),
    db: Session = Depends(get_db)
):
    new_app = App(
        name=name,
        subdomain=subdomain,
        app_type=app_type,
        main_file=main_file,
        port=port
    )
    db.add(new_app)
    db.commit()
    
    # Create directory
    get_app_dir(name)
    
    if port:
        reload_caddy()
        
    return RedirectResponse(url=f"/app/{new_app.id}", status_code=303)

@app.get("/app/{app_id}", response_class=HTMLResponse)
async def view_app(request: Request, app_id: int, db: Session = Depends(get_db)):
    app_obj = db.query(App).filter(App.id == app_id).first()
    if not app_obj:
        raise HTTPException(status_code=404, detail="App not found")
    
    logs = get_app_logs(app_obj.name)
    settings = get_settings(db)
    return templates.TemplateResponse(request=request, name="app_details.html", context={
        "app": app_obj,
        "logs": logs,
        "domain": f"{app_obj.subdomain}.{settings.base_domain}" if app_obj.subdomain else None
    })

@app.post("/app/{app_id}/action")
async def app_action(app_id: int, action: str = Form(...), db: Session = Depends(get_db)):
    if action == "start":
        start_app(app_id)
    elif action == "stop":
        stop_app(app_id)
    elif action == "restart":
        stop_app(app_id)
        start_app(app_id)
    
    return RedirectResponse(url=f"/app/{app_id}", status_code=303)

@app.post("/app/{app_id}/upload")
async def app_upload(app_id: int, file: UploadFile = File(...), db: Session = Depends(get_db)):
    app_obj = db.query(App).filter(App.id == app_id).first()
    if not app_obj:
        raise HTTPException(status_code=404, detail="App not found")
    
    app_dir = get_app_dir(app_obj.name)
    file_path = os.path.join(app_dir, file.filename)
    
    with open(file_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)
        
    # Se for zip, poderia extrair aqui. Para simplificar, apenas salvamos.
    import zipfile
    if file.filename.endswith(".zip"):
        with zipfile.ZipFile(file_path, 'r') as zip_ref:
            zip_ref.extractall(app_dir)
            
    return RedirectResponse(url=f"/app/{app_id}", status_code=303)

@app.get("/api/logs/{app_id}")
async def api_logs(app_id: int, db: Session = Depends(get_db)):
    app_obj = db.query(App).filter(App.id == app_id).first()
    if not app_obj:
        raise HTTPException(status_code=404, detail="App not found")
    return {"logs": get_app_logs(app_obj.name)}
