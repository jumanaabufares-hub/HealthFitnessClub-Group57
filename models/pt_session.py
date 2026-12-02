from datetime import datetime
from sqlalchemy import Integer, DateTime, ForeignKey, CheckConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship
from database import Base


class PTSession(Base):
    __tablename__ = "pt_sessions"

    pt_session_id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)

    member_id: Mapped[int] = mapped_column(Integer, ForeignKey("members.member_id", ondelete="CASCADE"), nullable=False)
    trainer_id: Mapped[int] = mapped_column(Integer, ForeignKey("trainers.trainer_id"), nullable=False)
    room_id:Mapped[int] = mapped_column(Integer, ForeignKey("rooms.room_id"), nullable=False)

    start_time: Mapped[datetime] = mapped_column(DateTime, nullable=False)
    end_time: Mapped[datetime] = mapped_column(DateTime, nullable=False)

    trainer: Mapped["Trainer"] = relationship("Trainer", back_populates="pt_sessions")
    member: Mapped["Member"] = relationship()
    room: Mapped["Room"] = relationship("Room", back_populates="pt_sessions")

    __table_args__ = (
        CheckConstraint('start_time < end_time', name='check_session_times'),
    )