from fastapi import APIRouter, Depends, status
from sqlalchemy import select, update
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.database import get_db
from app.errors import NotFoundError, UnauthorizedError
from app.models.user import Address, User
from app.schemas.auth import UserSummary
from app.schemas.common import MessageResponse
from app.schemas.user import (
    AddressCreate,
    AddressOut,
    AddressUpdate,
    PasswordChangeRequest,
    ProfileUpdateRequest,
)
from app.security import hash_password, verify_password

router = APIRouter(prefix="/users", tags=["Users & Addresses"])


@router.get("/me", response_model=UserSummary)
def get_profile(user: User = Depends(get_current_user)):
    return UserSummary.model_validate(user)


@router.patch("/me", response_model=UserSummary)
def update_profile(
    payload: ProfileUpdateRequest,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    user.full_name = payload.full_name.strip()
    user.phone = payload.phone.strip() if payload.phone else None
    db.commit()
    db.refresh(user)
    return UserSummary.model_validate(user)


@router.post("/me/password", response_model=MessageResponse)
def change_password(
    payload: PasswordChangeRequest,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    if not verify_password(payload.current_password, user.password_hash):
        raise UnauthorizedError("Current password is incorrect.", code="invalid_password")
    user.password_hash = hash_password(payload.new_password)
    db.commit()
    return MessageResponse(message="Password updated successfully.")


@router.get("/me/addresses", response_model=list[AddressOut])
def list_addresses(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    stmt = (
        select(Address)
        .where(Address.user_id == user.id)
        .order_by(Address.is_default.desc(), Address.created_at.desc())
    )
    return [AddressOut.model_validate(a) for a in db.execute(stmt).scalars().all()]


@router.post("/me/addresses", response_model=AddressOut, status_code=status.HTTP_201_CREATED)
def create_address(
    payload: AddressCreate,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    existing_count = len(
        db.execute(select(Address.id).where(Address.user_id == user.id)).scalars().all()
    )
    make_default = payload.is_default or existing_count == 0
    if make_default:
        db.execute(update(Address).where(Address.user_id == user.id).values(is_default=False))

    addr = Address(
        user_id=user.id,
        label=payload.label.strip(),
        recipient_name=payload.recipient_name.strip(),
        line1=payload.line1.strip(),
        line2=payload.line2.strip() if payload.line2 else None,
        city=payload.city.strip(),
        state=payload.state.strip(),
        postal_code=payload.postal_code.strip(),
        country=payload.country.upper(),
        phone=payload.phone.strip() if payload.phone else None,
        is_default=make_default,
    )
    db.add(addr)
    db.commit()
    db.refresh(addr)
    return AddressOut.model_validate(addr)


@router.patch("/me/addresses/{address_id}", response_model=AddressOut)
def update_address(
    address_id: str,
    payload: AddressUpdate,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    addr = (
        db.execute(select(Address).where(Address.id == address_id, Address.user_id == user.id))
        .scalars()
        .first()
    )
    if not addr:
        raise NotFoundError("Address not found")

    updates = payload.model_dump(exclude_unset=True)
    if updates.get("is_default") is True:
        db.execute(update(Address).where(Address.user_id == user.id).values(is_default=False))
    if "country" in updates and updates["country"]:
        updates["country"] = updates["country"].upper()
    for field, value in updates.items():
        setattr(addr, field, value)
    db.commit()
    db.refresh(addr)
    return AddressOut.model_validate(addr)


@router.delete("/me/addresses/{address_id}", response_model=MessageResponse)
def delete_address(
    address_id: str,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    addr = (
        db.execute(select(Address).where(Address.id == address_id, Address.user_id == user.id))
        .scalars()
        .first()
    )
    if not addr:
        raise NotFoundError("Address not found")
    db.delete(addr)
    db.commit()
    return MessageResponse(message="Address removed.")
