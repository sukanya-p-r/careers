from sqlalchemy import Column, Integer, String, DateTime, Text
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from app.database import Base

class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    first_name = Column(String(50), nullable=True)
    last_name = Column(String(50), nullable=True)
    email = Column(String(120), unique=True, index=True, nullable=False)    
    otp = Column(String(6), nullable=True)    
    last_logged_in = Column(DateTime(timezone=True), nullable=True)
    refresh_token = Column(Text, nullable=True)
    refresh_token_expiry = Column(DateTime(timezone=True), nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now()) 

    otps = relationship("OTPVerification", back_populates="user")   
