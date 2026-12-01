from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.database import get_db
from app.models import TeamMember
from app.schemas import TeamMemberCreate, TeamMemberUpdate, TeamMemberOut
router = APIRouter(tags=["Team Members"])

@router.post("/team-members", response_model=TeamMemberOut, status_code=201)
def create_member(payload: TeamMemberCreate, db: Session = Depends(get_db)):
    if payload.email and db.query(TeamMember).filter(TeamMember.email == payload.email).first():
        raise HTTPException(409, "A team member with this email already exists")
    obj=TeamMember(**payload.model_dump()); db.add(obj); db.commit(); db.refresh(obj); return obj

@router.get("/team-members", response_model=list[TeamMemberOut])
def list_members(active_only: bool = True, db: Session = Depends(get_db)):
    q=db.query(TeamMember)
    if active_only: q=q.filter(TeamMember.is_active == True)
    return q.order_by(TeamMember.full_name.asc()).all()

@router.get("/team-members/{member_id}", response_model=TeamMemberOut)
def get_member(member_id: int, db: Session = Depends(get_db)):
    obj=db.get(TeamMember,member_id)
    if not obj: raise HTTPException(404,"Team member not found")
    return obj

@router.patch("/team-members/{member_id}", response_model=TeamMemberOut)
def update_member(member_id: int, payload: TeamMemberUpdate, db: Session = Depends(get_db)):
    obj=db.get(TeamMember,member_id)
    if not obj: raise HTTPException(404,"Team member not found")
    data=payload.model_dump(exclude_unset=True)
    if data.get("email") and db.query(TeamMember).filter(TeamMember.email==data["email"],TeamMember.id!=member_id).first():
        raise HTTPException(409,"A team member with this email already exists")
    for k,v in data.items(): setattr(obj,k,v)
    db.commit(); db.refresh(obj); return obj

@router.delete("/team-members/{member_id}", response_model=TeamMemberOut)
def deactivate_member(member_id: int, db: Session = Depends(get_db)):
    obj=db.get(TeamMember,member_id)
    if not obj: raise HTTPException(404,"Team member not found")
    obj.is_active=False
    db.commit(); db.refresh(obj); return obj
