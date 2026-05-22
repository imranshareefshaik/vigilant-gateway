import logging
import uuid
from typing import Any, Dict

from fastapi import APIRouter, HTTPException, status
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field

from core.database import save_transaction

logger = logging.getLogger(__name__)

router = APIRouter()


class TransactionRequest(BaseModel):
    target_url: str = Field(..., min_length=1)
    payload: Dict[str, Any]


@router.post("/submit-transaction", status_code=status.HTTP_202_ACCEPTED)
async def submit_transaction(transaction: TransactionRequest):
    transaction_id = str(uuid.uuid4())
    logger.info(
        "Received transaction submission for target_url=%s",
        transaction.target_url,
    )

    try:
        # Synchronous database call directly, no await needed
        save_transaction(
            transaction_id,
            transaction.target_url,
            transaction.payload,
        )

        logger.info(
            "Transaction %s queued successfully for target_url=%s",
            transaction_id,
            transaction.target_url,
        )
        return JSONResponse(
            status_code=status.HTTP_202_ACCEPTED,
            content={
                "transaction_id": transaction_id,
                "status": "QUEUED",
                "message": "Transaction securely accepted",
            },
        )
    except Exception as exc:
        logger.exception(
            "Failed to queue transaction %s for target_url=%s",
            transaction_id,
            transaction.target_url,
        )
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to queue transaction",
        ) from exc
@router.post("/mock-stripe")
async def mock_stripe(payload: dict):
    return {"status": "paid", "vendor_tracking": "ch_mock_123"}