from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
from ..core.database import get_db
from ..schemas.request import (
    RequestCreate, RequestUpdate, RequestResponse,
    RequestStatusUpdate, RequestApprove, RequestReject
)
from ..models.request import Request as RequestModel
from ..models.user import User
from datetime import datetime

router = APIRouter()


@router.get("/", response_model=List[RequestResponse])
def get_requests(
    skip: int = 0,
    limit: int = 100,
    status: str = None,
    type: str = None,
    priority: str = None,
    user_id: str = None,
    db: Session = Depends(get_db)
):
    """Get all requests with optional filtering"""
    query = db.query(RequestModel)

    if status:
        query = query.filter(RequestModel.status == status)
    if type:
        query = query.filter(RequestModel.type == type)
    if priority:
        query = query.filter(RequestModel.priority == priority)
    if user_id:
        query = query.filter(RequestModel.user_id == user_id)

    requests = query.order_by(RequestModel.created_at.desc()).offset(skip).limit(limit).all()
    return requests


@router.get("/{request_id}", response_model=RequestResponse)
def get_request(request_id: str, db: Session = Depends(get_db)):
    """Get request by ID"""
    request = db.query(RequestModel).filter(RequestModel.id == request_id).first()
    if not request:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Request not found"
        )
    return request


@router.post("/", response_model=RequestResponse, status_code=status.HTTP_201_CREATED)
def create_request(request_data: RequestCreate, db: Session = Depends(get_db)):
    """Create a new request"""
    # Verify user exists
    user = db.query(User).filter(User.id == request_data.user_id).first()
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )

    new_request = RequestModel(
        user_id=request_data.user_id,
        type=request_data.type,
        description=request_data.description,
        priority=request_data.priority,
        assigned_to=request_data.assigned_to,
        status="pending"
    )

    db.add(new_request)
    db.commit()
    db.refresh(new_request)
    return new_request


@router.put("/{request_id}", response_model=RequestResponse)
def update_request(request_id: str, request_update: RequestUpdate, db: Session = Depends(get_db)):
    """Update request by ID"""
    request = db.query(RequestModel).filter(RequestModel.id == request_id).first()
    if not request:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Request not found"
        )

    # Update request fields
    update_data = request_update.model_dump(exclude_unset=True)

    # Handle status change to approved/rejected
    if "status" in update_data and update_data["status"] in ["approved", "rejected"]:
        if request.status not in ["approved", "rejected"]:
            update_data["processed_at"] = datetime.utcnow()

    for field, value in update_data.items():
        setattr(request, field, value)

    db.commit()
    db.refresh(request)
    return request


@router.delete("/{request_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_request(request_id: str, db: Session = Depends(get_db)):
    """Delete request by ID"""
    request = db.query(RequestModel).filter(RequestModel.id == request_id).first()
    if not request:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Request not found"
        )

    db.delete(request)
    db.commit()
    return None


@router.get("/user/{user_id}", response_model=List[RequestResponse])
def get_requests_by_user(
    user_id: str,
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db)
):
    """Get all requests for a specific user"""
    # Verify user exists
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )

    requests = db.query(RequestModel).filter(
        RequestModel.user_id == user_id
    ).order_by(RequestModel.created_at.desc()).offset(skip).limit(limit).all()

    return requests


@router.get("/pending", response_model=List[RequestResponse])
def get_pending_requests(db: Session = Depends(get_db)):
    """Get all pending requests"""
    requests = db.query(RequestModel).filter(RequestModel.status == "pending").all()
    return requests


@router.get("/approved", response_model=List[RequestResponse])
def get_approved_requests(db: Session = Depends(get_db)):
    """Get all approved requests"""
    requests = db.query(RequestModel).filter(RequestModel.status == "approved").all()
    return requests


@router.get("/rejected", response_model=List[RequestResponse])
def get_rejected_requests(db: Session = Depends(get_db)):
    """Get all rejected requests"""
    requests = db.query(RequestModel).filter(RequestModel.status == "rejected").all()
    return requests


@router.put("/{request_id}/status", response_model=RequestResponse)
def update_request_status(
    request_id: str,
    status_update: RequestStatusUpdate,
    db: Session = Depends(get_db)
):
    """Update request status"""
    request = db.query(RequestModel).filter(RequestModel.id == request_id).first()
    if not request:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Request not found"
        )

    request.status = status_update.status

    # Set processed_at timestamp if status is approved or rejected
    if status_update.status in ["approved", "rejected"] and not request.processed_at:
        request.processed_at = datetime.utcnow()

    db.commit()
    db.refresh(request)
    return request


@router.put("/{request_id}/approve", response_model=RequestResponse)
def approve_request(
    request_id: str,
    approve_data: RequestApprove,
    db: Session = Depends(get_db)
):
    """Approve a request"""
    request = db.query(RequestModel).filter(RequestModel.id == request_id).first()
    if not request:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Request not found"
        )

    if request.status != "pending":
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Can only approve pending requests"
        )

    request.status = "approved"
    request.processed_at = datetime.utcnow()

    # In production, store the approval notes
    # For now, we just acknowledge them

    db.commit()
    db.refresh(request)
    return request


@router.put("/{request_id}/reject", response_model=RequestResponse)
def reject_request(
    request_id: str,
    reject_data: RequestReject,
    db: Session = Depends(get_db)
):
    """Reject a request"""
    request = db.query(RequestModel).filter(RequestModel.id == request_id).first()
    if not request:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Request not found"
        )

    if request.status != "pending":
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Can only reject pending requests"
        )

    request.status = "rejected"
    request.processed_at = datetime.utcnow()

    # In production, store the rejection reason
    # For now, we just acknowledge it

    db.commit()
    db.refresh(request)
    return request
