from fastapi import FastAPI


app = FastAPI(
    title="Catalog Service",
    description="API for accessing catalog items",
    version="1.0.0"
)

@app.get("/")
def root():
    return {"message": "Welcome to Catalog Service"}

@app.get("/health")
def health_check():
    return {"status": "healthy"}