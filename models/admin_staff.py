
from sqlalchemy import Integer, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship
from database import Base


# Stores administrative staff information
class AdminStaff(Base):
    __tablename__ = "admin_staff"

    # Unique ID for each admin
    admin_id: Mapped[int] = mapped_column(
        Integer, primary_key=True, autoincrement=True
    )

    # Admin's name and contact information
    first_name: Mapped[str] = mapped_column(Text, nullable=False)
    last_name: Mapped[str] = mapped_column(Text, nullable=False)
    email: Mapped[str] = mapped_column(Text, unique=True, nullable=False)
    #added relatiionship with invoice
    invoices: Mapped[list["Invoice"]] = relationship(
        back_populates="admin"
    )