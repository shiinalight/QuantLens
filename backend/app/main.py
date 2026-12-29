from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from app.api.routes import router
from app.quant_engine.market_data import MarketDataError

app = FastAPI(title="QuantLens API", version="0.1.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173",
        "https://quant-lens-five.vercel.app",
        "https://quant-lens-c5vn35mur-nooshinpourkamali-3199s-projects.vercel.app",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(router, prefix="/api")


@app.exception_handler(MarketDataError)
def market_data_error(request: Request, error: MarketDataError):
    return JSONResponse(status_code=502, content={"detail": str(error)})


@app.get("/")
def root():
    return {"name": "QuantLens API", "status": "running"}
