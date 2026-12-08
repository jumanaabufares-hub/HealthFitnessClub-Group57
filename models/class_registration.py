
from datetime import datetime
from sqlalchemy import Integer, ForeignKey, DateTime, UniqueConstraint, func
from sqlalchemy.orm import Mapped, mapped_column, relationship
from database import Base


# Stores member registrations for group classes
class ClassRegistration(Base):
    __tablename__ = "class_registrations"

    # Unique ID for each registration
    registration_id: Mapped[int] = mapped_column(
        Integer, primary_key=True, autoincrement=True
    )

    # Member who registered
    member_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey("members.member_id", ondelete="CASCADE"),
        nullable=False
    )

    # Class the member registered for
    class_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey("group_classes.class_id", ondelete="CASCADE"),
        nullable=False
    )

    # Automatically records when the member registers
    registration_date: Mapped[datetime] = mapped_column(
        DateTime, nullable=False, server_default=func.now()
    )

    # Connect registration to member and class
    member = relationship("Member")
    group_class = relationship("GroupClass")

    # Prevent duplicate registrations
    __table_args__ = (
        UniqueConstraint(
            "member_id",
            "class_id",
            name="unique_member_class_registration"
        ),
    )
