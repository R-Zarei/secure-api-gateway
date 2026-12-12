import time
import json
from fastapi import FastAPI, status, Request
from pydantic import BaseModel


app = FastAPI(
    title="Operations Service",
    description="API for operations management",
    version="1.0.0"
)

# Input model
class CreateJob(BaseModel):
    name: str
    description: str

# Output model
class Job(BaseModel):
    id : int
    name : str
    description : str
    status : str = "Pending"

# Temporary in memory storage
jobs: list[Job] = []

@app.get("/health")
def health():
    return {"status": "OK"}

@app.get("/jobs", response_model=list[Job])
def get_jobs():
    return jobs

@app.post("/jobs", response_model=Job, status_code=status.HTTP_201_CREATED)
def create_job(job: CreateJob):
    new_job = Job(
        id=len(jobs)+1,
        name=job.name,
        description=job.description,
        status="Pending",
    )
    jobs.append(new_job)
    return new_job

# Test endpoint for timeout error 504
@app.get("/test/slow")
def slow():
    time.sleep(5)
    return {"status": "finished"}


# Test endpoint for request forwarding
@app.post("/test/echo")
async def echo(request: Request):

    body = await request.body()

    try:
        body = json.loads(body) if body else None
    except json.JSONDecodeError:
        body = body.decode("utf-8", errors="replace")

    return {
        "method": request.method,
        "path": request.url.path,
        "query": dict(request.query_params),
        "body": body,
        "headers": {
            key: value
            for key, value in request.headers.items()
            if key.lower() in [
                "content-type",
                "x-request-id",
                "authorization",
                "cookie",
                "x-forwarded-for",
            ]
        },
    }