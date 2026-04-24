from fastapi import FastAPI
from src.api.rbac_routes import router as rbac_router
from src.api.ui_controls_routes import router as ui_controls_router
from src.database import engine, Base

# Create database tables
Base.metadata.create_all(bind=engine)

app = FastAPI(title="User Management Service")

app.include_router(rbac_router)
app.include_router(ui_controls_router)

@app.get("/health")
def health_check():
    return {"status": "ok"}
