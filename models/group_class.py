
from datetime import datetime
from sqlalchemy import Integer, Text, DateTime, ForeignKey, CheckConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship
from database import Base


# Stores group fitness class information
class GroupClass(Base):
    __tablename__ = "group_classes"

    # Unique ID for each class
    class_id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)

    # Basic class information
    class_name: Mapped[str] = mapped_column(Text, nullable=False)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)

    # Admin who creates the class
    admin_id: Mapped[int] = mapped_column(
        ForeignKey("admin_staff.admin_id"), nullable=False
    )

    # Trainer and room assigned to the class
    trainer_id: Mapped[int] = mapped_column(
        ForeignKey("trainers.trainer_id"), nullable=False
    )
    room_id: Mapped[int] = mapped_column(
        ForeignKey("rooms.room_id"), nullable=False
    )

    # Class schedule
    start_time: Mapped[datetime] = mapped_column(DateTime, nullable=False)
    end_time: Mapped[datetime] = mapped_column(DateTime, nullable=False)

    # Maximum number of members allowed
    capacity: Mapped[int] = mapped_column(Integer, nullable=False)

    # Connect the class to its trainer and room
    trainer = relationship("Trainer")
    room = relationship("Room")

    # Make sure the class has valid times and capacity
    __table_args__ = (
        CheckConstraint("start_time < end_time", name="check_class_times"),
        CheckConstraint("capacity > 0", name="check_class_capacity"),
    )
