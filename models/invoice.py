from datetime import date
from sqlalchemy import Integer, ForeignKey, Text, Date
from sqlalchemy.orm import Mapped, mapped_column
from database import Base


class Invoice(Base):
    __tablename__ = "invoices"

    invoice_id:Mapped[int]=mapped_column(Integer, primary_key=True, autoincrement=True)

    member_id:Mapped[int]=mapped_column(Integer, ForeignKey("members.member_id"), nullable=False)

    admin_id:Mapped[int]=mapped_column(Integer, ForeignKey("admin_staff.admin_id"), nullable=False)
    issue_date:Mapped[date]=mapped_column(Date, nullable=False)

    invoice_status:Mapped[str]=mapped_column(Text, nullable=False, default="Unpaid")
