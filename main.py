from fastapi import FastAPI

app = FastAPI()


@app.get("/")
async def presentation():
    return {"message": "Mini Status API is running"}


@app.get("/health")
async def health():
    return {"status": "healthy"}
