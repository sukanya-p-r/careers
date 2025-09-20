from fastapi import APIRouter, Depends, HTTPException, BackgroundTasks
from sqlalchemy.orm import Session
from datetime import datetime, timedelta
import random

from app.database import get_db
from app.user.models.user import User
from app.user.models.otp_verifications import OTPVerification
from app.user.schemas.auth import Token, OTPRequest, OTPVerifyRequest, RefreshRequest
from app.utils.auth.jwt_handler import create_access_token, create_refresh_token, verify_refresh_token
from app.utils.auth.email_service import send_otp_email

router = APIRouter()


# ----------------------
# Helper to generate OTP
# ----------------------
def generate_otp() -> str:
    return str(random.randint(100000, 999999))


# ----------------------
# Request OTP
# ----------------------
@router.post("/request-otp")
def request_otp(req: OTPRequest, background_tasks: BackgroundTasks, db: Session = Depends(get_db)):
    email = req.email.lower()

    # Check if user exists, create if not
    db_user = db.query(User).filter(User.email == email).first()
    if not db_user:
        db_user = User(
            first_name="",
            last_name="",
            email=email,
            created_at=datetime.utcnow()
        )
        db.add(db_user)
        db.commit()
        db.refresh(db_user)

    # Generate OTP
    otp_code = generate_otp()
    expires_at = datetime.utcnow() + timedelta(minutes=10)

    otp_record = OTPVerification(
        user_id=db_user.id,
        otp_code=otp_code,
        expires_at=expires_at,
        used=False
    )
    db.add(otp_record)
    db.commit()

    # Send OTP via email in background
    background_tasks.add_task(send_otp_email, to_email=email, otp_code=otp_code)

    return {"message": "OTP sent successfully to your email"}


# ----------------------
# Verify OTP
# ----------------------
@router.post("/verify-otp", response_model=Token)
def verify_otp(req: OTPVerifyRequest, db: Session = Depends(get_db)):
    email = req.email.lower()
    user = db.query(User).filter(User.email == email).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    otp_record = db.query(OTPVerification).filter(
        OTPVerification.user_id == user.id,
        OTPVerification.otp_code == req.otp,
        OTPVerification.used == False,
        OTPVerification.expires_at > datetime.utcnow()
    ).first()

    if not otp_record:
        raise HTTPException(status_code=400, detail="Invalid or expired OTP")

    # Mark OTP as used
    otp_record.used = True
    db.commit()

    # Generate JWT tokens
    access_token = create_access_token(data={"sub": str(user.id)})
    refresh_token, refresh_expiry = create_refresh_token(data={"sub": str(user.id)})

    # Save refresh token in DB
    user.refresh_token = refresh_token
    user.refresh_token_expiry = refresh_expiry
    user.last_logged_in = datetime.utcnow()
    db.commit()

    return {
        "access_token": access_token,
        "refresh_token": refresh_token,
        "token_type": "bearer"
    }


# ----------------------
# Refresh Tokens
# ----------------------
@router.post("/auth/refresh", response_model=Token)
def refresh_tokens(req: RefreshRequest, db: Session = Depends(get_db)):
    payload = verify_refresh_token(req.refresh_token)
    if not payload:
        raise HTTPException(status_code=401, detail="Invalid or expired refresh token")

    user_id = payload.get("sub")
    db_user = db.query(User).filter(User.id == user_id).first()

    if not db_user or db_user.refresh_token != req.refresh_token:
        raise HTTPException(status_code=401, detail="Refresh token not valid")

    access_token = create_access_token(data={"sub": str(db_user.id)})
    new_refresh_token, refresh_expiry = create_refresh_token(data={"sub": str(db_user.id)})

    db_user.refresh_token = new_refresh_token
    db_user.refresh_token_expiry = refresh_expiry
    db.commit()

    return {
        "access_token": access_token,
        "refresh_token": new_refresh_token,
        "token_type": "bearer"
    }