from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
from sqlalchemy import and_
from ..core.database import get_db
from ..schemas.issue import (
    IssueCreate, IssueUpdate, IssueResponse,
    IssueStatusUpdate, IssueAssign, IssueStats
)
from ..models.issue import Issue
from ..models.user import User
from datetime import datetime

router = APIRouter()


@router.get("/", response_model=List[IssueResponse])
def get_issues(
    skip: int = 0,
    limit: int = 100,
    status: str = None,
    type: str = None,
    priority: str = None,
    user_id: str = None,
    db: Session = Depends(get_db)
):
    """Get all issues with optional filtering"""
    query = db.query(Issue)

    if status:
        query = query.filter(Issue.status == status)
    if type:
        query = query.filter(Issue.type == type)
    if priority:
        query = query.filter(Issue.priority == priority)
    if user_id:
        query = query.filter(Issue.user_id == user_id)

    issues = query.order_by(Issue.created_at.desc()).offset(skip).limit(limit).all()
    return issues


@router.get("/{issue_id}", response_model=IssueResponse)
def get_issue(issue_id: str, db: Session = Depends(get_db)):
    """Get issue by ID"""
    issue = db.query(Issue).filter(Issue.id == issue_id).first()
    if not issue:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Issue not found"
        )
    return issue


@router.post("/", response_model=IssueResponse, status_code=status.HTTP_201_CREATED)
def create_issue(issue_data: IssueCreate, db: Session = Depends(get_db)):
    """Create a new issue"""
    # Verify user exists
    user = db.query(User).filter(User.id == issue_data.user_id).first()
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )

    new_issue = Issue(
        user_id=issue_data.user_id,
        type=issue_data.type,
        description=issue_data.description,
        priority=issue_data.priority,
        assigned_to=issue_data.assigned_to,
        status="pending"
    )

    db.add(new_issue)
    db.commit()
    db.refresh(new_issue)
    return new_issue


@router.put("/{issue_id}", response_model=IssueResponse)
def update_issue(issue_id: str, issue_update: IssueUpdate, db: Session = Depends(get_db)):
    """Update issue by ID"""
    issue = db.query(Issue).filter(Issue.id == issue_id).first()
    if not issue:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Issue not found"
        )

    # Update issue fields
    update_data = issue_update.model_dump(exclude_unset=True)

    # Handle status change to resolved
    if "status" in update_data and update_data["status"] == "resolved" and issue.status != "resolved":
        update_data["resolved_at"] = datetime.utcnow()

    for field, value in update_data.items():
        setattr(issue, field, value)

    db.commit()
    db.refresh(issue)
    return issue


@router.delete("/{issue_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_issue(issue_id: str, db: Session = Depends(get_db)):
    """Delete issue by ID"""
    issue = db.query(Issue).filter(Issue.id == issue_id).first()
    if not issue:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Issue not found"
        )

    db.delete(issue)
    db.commit()
    return None


@router.get("/user/{user_id}", response_model=List[IssueResponse])
def get_issues_by_user(
    user_id: str,
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db)
):
    """Get all issues for a specific user"""
    # Verify user exists
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )

    issues = db.query(Issue).filter(
        Issue.user_id == user_id
    ).order_by(Issue.created_at.desc()).offset(skip).limit(limit).all()

    return issues


@router.get("/pending", response_model=List[IssueResponse])
def get_pending_issues(db: Session = Depends(get_db)):
    """Get all pending issues"""
    issues = db.query(Issue).filter(Issue.status == "pending").all()
    return issues


@router.get("/resolved", response_model=List[IssueResponse])
def get_resolved_issues(db: Session = Depends(get_db)):
    """Get all resolved issues"""
    issues = db.query(Issue).filter(Issue.status == "resolved").all()
    return issues


@router.put("/{issue_id}/status", response_model=IssueResponse)
def update_issue_status(
    issue_id: str,
    status_update: IssueStatusUpdate,
    db: Session = Depends(get_db)
):
    """Update issue status"""
    issue = db.query(Issue).filter(Issue.id == issue_id).first()
    if not issue:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Issue not found"
        )

    issue.status = status_update.status

    # Set resolved_at timestamp if status is resolved
    if status_update.status == "resolved" and not issue.resolved_at:
        issue.resolved_at = datetime.utcnow()

    db.commit()
    db.refresh(issue)
    return issue


@router.put("/{issue_id}/assign", response_model=IssueResponse)
def assign_issue(
    issue_id: str,
    assign_data: IssueAssign,
    db: Session = Depends(get_db)
):
    """Assign issue to a user"""
    issue = db.query(Issue).filter(Issue.id == issue_id).first()
    if not issue:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Issue not found"
        )

    # Verify assigned user exists
    user = db.query(User).filter(User.id == assign_data.assigned_to).first()
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Assigned user not found"
        )

    issue.assigned_to = assign_data.assigned_to

    # Update status to in-progress if currently pending
    if issue.status == "pending":
        issue.status = "in-progress"

    db.commit()
    db.refresh(issue)
    return issue
