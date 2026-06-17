from sqlalchemy import Column, Integer, String, Boolean, Enum
from database import Base
import enum

class AppType(str, enum.Enum):
    bot_python = "bot_python"
    bot_node = "bot_node"
    website_python = "website_python"
    website_node = "website_node"

class App(Base):
    __tablename__ = "apps"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, unique=True, index=True)
    subdomain = Column(String, unique=True, index=True)
    app_type = Column(String)  # bot_python, bot_node, etc.
    main_file = Column(String) # e.g., main.py or index.js
    port = Column(Integer, unique=True, nullable=True) # For web apps/proxy
    is_running = Column(Boolean, default=False)
    pid = Column(Integer, nullable=True)

class Settings(Base):
    __tablename__ = "settings"

    id = Column(Integer, primary_key=True, index=True)
    base_domain = Column(String, default="")
    admin_password = Column(String, default="")
    setup_complete = Column(Boolean, default=False)
