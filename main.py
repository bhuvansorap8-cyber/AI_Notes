from fastapi import FastAPI
from .routes import upload, generate


app = FastAPI(title="AI Presentation Generator")

app.include_router(upload.router)
app.include_router(generate.router)


@app.get("/")
def home():
    return {"message": "AI Presentation Generator Running"}

