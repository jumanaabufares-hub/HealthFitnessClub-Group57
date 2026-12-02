from sqlalchemy import Integer, Text, CheckConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship
from database import Base

class Room(Base):
    __tablename__ = "rooms"

    room_id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    room_name: Mapped[str] = mapped_column(Text, nullable=False, unique=True)
    capacity: Mapped[int] = mapped_column(Integer, nullable=False)

    pt_sessions: Mapped[list["PTSession"]] = relationship("PTSession", back_populates="room", cascade="all, delete-orphan")
    

    __table_args__ = (
        CheckConstraint('capacity > 0', name='check_room_capacity'),
    )