from datetime import datetime
from decimal import Decimal
from sqlalchemy import Integer, Text, Numeric, DateTime, ForeignKey, func
from sqlalchemy.orm import Mapped, mapped_column, relationship
from database import Base


class Payment(Base):
    __tablename__ = "payments"

    payment_id: Mapped[int]=mapped_column(Integer, primary_key=True, autoincrement=True)

    invoice_id: Mapped[int]=mapped_column(Integer, ForeignKey("invoices.invoice_id"), nullable=False)

    amount_paid:Mapped[Decimal]=mapped_column(Numeric(scale= 2), nullable=False)

    payment_method:Mapped[str]=mapped_column(Text, nullable=False)
    payment_date:Mapped[datetime] =mapped_column(DateTime, nullable=False, server_default=func.now())
    payment_status: Mapped[str]=mapped_column(Text, nullable=False, default="Completed")
    invoice: Mapped["Invoice"] = relationship(back_populates="payments")
