from database import Base, engine, SessionLocal

#import models so SQLAlchemy registers their tables
from models.invoice import Invoice
from models.invoice_line_item import InvoiceLineItem
from models.payment import Payment



#Generate bills (invoice)
def generate_invoice(member_id, admin_id, issue_date):
    new_invoice=Invoice(member_id=member_id,
                        admin_id=admin_id,
                        issue_date=issue_date)
    with SessionLocal() as session:
        session.add(new_invoice)
        session.commit()
        return new_invoice.invoice_id

#add line items
def add_line_item(invoice_id, service_type, amount):
    with SessionLocal() as session:
        #get invoice with requested id
        invoice = session.get(Invoice, invoice_id)

        if invoice is None:
            return None

        new_line_item = InvoiceLineItem(
            invoice_id=invoice_id,
            service_type=service_type,
            amount=amount
        )
        session.add(new_line_item)
        session.commit()
        return new_line_item.line_item_id



#record payments
def record_payment(invoice_id, amount_paid, payment_method):
    with SessionLocal() as session:
        invoice = session.get(Invoice, invoice_id)

        if invoice is None:
            return None

        # new payment record:
        new_payment = Payment(
            invoice_id=invoice_id,
            amount_paid=amount_paid,
            payment_method=payment_method
        )
        session.add(new_payment)
        session.commit()

        return new_payment.payment_id



#Simulate status updates
def update_invoice_status(invoice_id, new_status):
    with SessionLocal() as session:
        invoice = session.get(Invoice, invoice_id)
        if invoice is None:
            return None
        #possible statuses
        statuses = {"Unpaid", "Partially Paid", "Paid"}

        if new_status not in statuses:
            return None

        invoice.invoice_status = new_status
        session.commit()

        return True
