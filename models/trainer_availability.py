from datetime import datetime
from sqlalchemy import Integer, DateTime, ForeignKey, CheckConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship
from database import Base

class TrainerAvailability(Base):
    __tablename__ = "trainer_availability"

    trainer_id: Mapped[int] = mapped_column(Integer, ForeignKey("trainers.trainer_id", ondelete="CASCADE"), primary_key=True)
    start_time: Mapped[datetime] = mapped_column(DateTime, primary_key=True)
    end_time: Mapped[datetime] = mapped_column(DateTime, nullable=False)

    trainer: Mapped["Trainer"] = relationship("Trainer", back_populates="availability")

    __table_args__ = (
        CheckConstraint('start_time < end_time', name='check_availability_times'),
    )