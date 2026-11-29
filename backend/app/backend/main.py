from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from .configureDB import settings
from .database import client
from .routes.invoices import router as invoices_router
from .routes.reports import router as reports_router

from backend.database import create_invoice_indexes
@asynccontextmanager
async def lifespan(app: FastAPI):

    client.admin.command("ping")

    print("MongoDB connected successfully")

    yield

    client.close()


app = FastAPI(
    title="Invoice and SLA Dispute Resolver",
    version="1.0.0",
    lifespan=lifespan
)

app.include_router(invoices_router)

app.include_router(reports_router)


app.add_middleware(
    CORSMiddleware,
    allow_origins=[settings.FRONTEND_URL],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"]
)


@app.get("/")
def root():

    return {
        "message": "Invoice Resolver Backend is running"
    }


@app.get("/health")
def health():

    client.admin.command("ping")

    return {
        "backend": "running",
        "mongodb": "connected"
    }

create_invoice_indexes()