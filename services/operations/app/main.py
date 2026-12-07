from fastapi import FastAPI, status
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
