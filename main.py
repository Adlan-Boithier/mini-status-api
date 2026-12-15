from fastapi import FastAPI

app = FastAPI()

@app.get("/")

async def presentation():
    return {"message": "A small service that shows the health of the service. It is a simple FastAPI application that responds to GET requests at the root."}

@app.get("/health")

async def health():
    return {"status": "healthy"}