import asyncio
from contextlib import asynccontextmanager
from fastapi import FastAPI

from core.database import init_db
from core.routing import router
from services.gateway_worker import process_queued_transactions


@asynccontextmanager
async def lifespan(app: FastAPI):
    # This runs exactly when the server starts up
    init_db()
    
    # Start the background worker engine task
    worker_task = asyncio.create_task(process_queued_transactions())
    
    yield  # The application runs handles requests here...
    
    # Optional: This runs when the server shuts down
    worker_task.cancel()


app = FastAPI(title="Vigilant Gateway", lifespan=lifespan)

app.include_router(router)