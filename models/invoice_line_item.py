from decimal import Decimal   #needed for amount
from sqlalchemy import Integer, Text, Numeric, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship
from database import Base


class InvoiceLineItem(Base):
    __tablename__="invoice_line_items"

    line_item_id:Mapped[int]=mapped_column(Integer, primary_key=True, autoincrement=True)
    invoice_id:Mapped[int]=mapped_column(Integer, ForeignKey("invoices.invoice_id"), nullable=False)

    service_type:Mapped[str]=mapped_column(Text, nullable=False)
    #numeric(scale=2): number with 2 decimal places
    amount:Mapped[Decimal]= mapped_column(Numeric(scale=2), nullable=False)

    invoice: Mapped["Invoice"] = relationship(back_populates="line_items")
