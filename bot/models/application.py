"""Модели заявок и обратной связи"""
from datetime import datetime
from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, JSON, Text
from sqlalchemy.orm import relationship
from bot.models.database import Base


class VolunteerApplication(Base):
    """Модель заявки волонтера"""
    __tablename__ = "volunteer_applications"
    
    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    directions = Column(JSON, nullable=False)  # Массив выбранных направлений
    age = Column(Integer, nullable=True)
    region = Column(String(255), nullable=True)
    work_format = Column(String(50), nullable=True)  # очно/онлайн/оба
    hours_per_week = Column(Integer, nullable=True)
    experience_level = Column(String(50), nullable=True)  # новичок/знаток/супер-мастер
    volunteer_experience = Column(Text, nullable=True)  # До 400 символов
    other_direction = Column(Text, nullable=True)  # Если выбрано "Другое"
    status = Column(String(50), default="pending", nullable=False)  # pending/contacted/completed
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)
    
    # Связь
    user = relationship("User", back_populates="applications")
    
    def __repr__(self) -> str:
        return f"<VolunteerApplication(id={self.id}, user_id={self.user_id}, status={self.status})>"


class Feedback(Base):
    """Модель обратной связи"""
    __tablename__ = "feedback"
    
    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    message = Column(Text, nullable=False)
    type = Column(String(50), nullable=False)  # feedback/support
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    
    # Связь
    user = relationship("User", back_populates="feedbacks")
    
    def __repr__(self) -> str:
        return f"<Feedback(id={self.id}, user_id={self.user_id}, type={self.type})>"

