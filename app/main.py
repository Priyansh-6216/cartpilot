from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.api import products, suppliers, pages
from app.database import engine, Base

# Create database tables
Base.metadata.create_all(bind=engine)

app = FastAPI(title="Liquor Procurement Automation Platform")

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, replace with specific origins
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(products.router, prefix="/api/products", tags=["products"])
app.include_router(suppliers.router, prefix="/api/suppliers", tags=["suppliers"])
app.include_router(pages.router, tags=["pages"])

@app.get("/")
async def root():
    return {"message": "Liquor Procurement Automation Platform API"}

@app.get("/health")
async def health_check():
    return {"status": "healthy"}