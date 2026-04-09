from fastapi import FastAPI
from contextlib import asynccontextmanager
import httpx
from routers import job_intelligence


@asynccontextmanager
async def lifespan(_app: FastAPI):
    # --- Startup ---
    # Create a single client to be shared across the app
    app.state.http_client = httpx.AsyncClient()
    print("SDE Tooling: HTTP Client initialized")

    yield

    # --- Shutdown ---
    await app.state.http_client.aclose()
    print("SDE Tooling: HTTP Client closed")


app = FastAPI(lifespan=lifespan)

app.include_router(
    job_intelligence.router,
    prefix="/api/job-intelligence",
    tags=["job_intelligence"],
)


@app.get("/")
def read_root():
    return {"This is Penny Fang's personal AI toolkit"}
