
from pathlib import Path
from typing import Literal

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, ConfigDict, Field

from src.predict import predict_bond


# Project and frontend paths
PROJECT_ROOT = Path(__file__).resolve().parents[1]
FRONTEND_DIST = PROJECT_ROOT / "frontend" / "dist"
FRONTEND_INDEX = FRONTEND_DIST / "index.html"


# Create FastAPI application
app = FastAPI(
    title="Illiquid Asset Valuation API",
    description="Predicts bond prices with uncertainty intervals.",
    version="1.0.0"
)


# CORS configuration for local frontend development
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173"
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Serve React static assets
if (FRONTEND_DIST / "assets").exists():
    app.mount(
        "/assets",
        StaticFiles(directory=FRONTEND_DIST / "assets"),
        name="assets"
    )


# Input validation model
class BondInput(BaseModel):
    model_config = ConfigDict(allow_inf_nan=False)

    previous_price: float = Field(gt=0)
    previous_trade_count: float = Field(ge=0)
    previous_qvolume: float = Field(ge=0)
    previous_dvolume: float = Field(ge=0)
    bond_age: float = Field(ge=0)
    bond_maturity: float = Field(ge=0)
    bond_amt_outstanding: float = Field(gt=0)
    ff12num: float
    days_since_previous_trade: float = Field(gt=0)

    liquidity_group: Literal[
        "Illiquid",
        "Liquid",
        "Moderately Liquid",
        "No Training Classification"
    ] = "No Training Classification"


# Home endpoint - serve React frontend
@app.get("/")
def home():
    if FRONTEND_INDEX.exists():
        return FileResponse(FRONTEND_INDEX)

    return {
        "message": "Frontend build not found. Please build the React frontend."
    }


# Bond price prediction endpoint
@app.post("/predict")
def predict(input_data: BondInput):
    try:
        bond_data = input_data.model_dump(
            exclude={"liquidity_group"}
        )

        result = predict_bond(
            bond_data,
            liquidity_group=input_data.liquidity_group
        )

        return result

    except ValueError as error:
        raise HTTPException(
            status_code=400,
            detail=str(error)
        )

    except Exception:
        raise HTTPException(
            status_code=500,
            detail="An error occurred while predicting the bond price."
        )
