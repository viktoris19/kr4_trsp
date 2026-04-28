from fastapi import FastAPI
from app.database import SessionLocal
from app.models import Product

app = FastAPI()

@app.get("/")
def root():
    return {"message": "Migrations Demo"}

@app.get("/products")
def list_products():
    db = SessionLocal()
    products = db.query(Product).all()
    db.close()
    return products
