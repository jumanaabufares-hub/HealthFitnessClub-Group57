from datetime import date
from sqlalchemy import Integer, ForeignKey, Text, Date
from sqlalchemy.orm import Mapped, mapped_column, relationship
from database import Base


class Invoice(Base):
    __tablename__ = "invoices"

    invoice_id:Mapped[int]=mapped_column(Integer, primary_key=True, autoincrement=True)

    member_id:Mapped[int]=mapped_column(Integer, ForeignKey("members.member_id"), nullable=False)

    admin_id:Mapped[int]=mapped_column(Integer, ForeignKey("admin_staff.admin_id"), nullable=False)
    issue_date:Mapped[date]=mapped_column(Date, nullable=False)

    invoice_status:Mapped[str]=mapped_column(Text, nullable=False, default="Unpaid")
    member: Mapped["Member"] = relationship(back_populates="invoices")
    line_items: Mapped[list["InvoiceLineItem"]] = relationship(back_populates="invoice")
    payments: Mapped[list["Payment"]] = relationship(back_populates="invoice")
    admin: Mapped["AdminStaff"] = relationship( back_populates="invoices")