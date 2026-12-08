#sample data for the whole project: at least 5 rows in every table. safe to run more than once
#run from the project root:   python3 -m app.seed
from datetime import date, datetime, time, timedelta
from decimal import Decimal
from sqlalchemy import select
from database import SessionLocal

#importing these also creates all tables, the trigger and the index if needed
from app.member_operations import user_registration, add_fitness_goal, add_health_metric
from app.trainer_operations import add_trainer, set_availability
from app.pt_session_operations import book_pt_session
from app.room_class_operations import create_group_class, register_for_class
from app.billing_operations import generate_invoice, add_line_item, record_payment

from models.member import Member
from models.trainer import Trainer
from models.trainer_availability import TrainerAvailability
from models.room import Room
from models.admin_staff import AdminStaff
from models.group_class import GroupClass
from models.invoice import Invoice


# ---------- the sample data ----------

ROOMS = [("Studio A", 20), ("Studio B", 15), ("Spin Room", 25), ("PT Room 1", 3), ("PT Room 2", 3)]

TRAINERS = [
    ("Sam", "Lee", "sam.lee@example.com", "6131110001", "strength"),
    ("Dana", "Kim", "dana.kim@example.com", "6131110002", "cardio"),
    ("Priya", "Patel", "priya.patel@example.com", "6131110003", "yoga"),
    ("Marcus", "Brown", "marcus.brown@example.com", "6131110004", "boxing"),
    ("Elena", "Rossi", "elena.rossi@example.com", "6131110005", "mobility"),
]

MEMBERS = [
    ("Alex", "Smith", date(1998, 3, 14), "male", "alex.smith@example.com", "6132220001"),
    ("Jordan", "Taylor", date(2001, 7, 2), "female", "jordan.taylor@example.com", "6132220002"),
    ("Chris", "Nguyen", date(1995, 11, 23), "male", "chris.nguyen@example.com", "6132220003"),
    ("Maya", "Haddad", date(2003, 1, 9), "female", "maya.haddad@example.com", "6132220004"),
    ("Omar", "Ali", date(1999, 5, 30), "male", "omar.ali@example.com", "6132220005"),
]

ADMINS = [
    ("Nadia", "Karim", "nadia.karim@club.example.com"),
    ("Liam", "Chen", "liam.chen@club.example.com"),
    ("Sofia", "Martin", "sofia.martin@club.example.com"),
    ("Ethan", "Roy", "ethan.roy@club.example.com"),
    ("Aisha", "Yusuf", "aisha.yusuf@club.example.com"),
]

#one class per trainer, matching their specialization: (class name, description, room, capacity)
CLASSES = [
    ("Strength Circuit", "Full-body strength stations", "Studio A", 15),
    ("Spin Basics", "Beginner indoor cycling", "Spin Room", 20),
    ("Power Yoga", "Strength-focused yoga flow", "Studio B", 12),
    ("Boxing Fundamentals", "Technique and conditioning", "Studio A", 12),
    ("Mobility Flow", "Stretching and joint mobility", "Studio B", 10),
]

#every invoice has the same 3 line items (total 120.00)
LINE_ITEMS = [
    ("Monthly membership", Decimal("60.00")),
    ("Personal training session", Decimal("45.00")),
    ("Group class", Decimal("15.00")),
]

#payments for each member's invoice, so all three statuses show up:
#paid in full, partially paid, paid in two payments, unpaid, paid in full
PAYMENTS = [
    [(Decimal("120.00"), "Credit card")],
    [(Decimal("50.00"), "Debit")],
    [(Decimal("70.00"), "Cash"), (Decimal("50.00"), "Credit card")],
    [],
    [(Decimal("120.00"), "Debit")],
]


def find_id(session, id_column, match_column, value):
    return session.scalars(select(id_column).where(match_column == value)).first()


def at(day, hour):
    return datetime.combine(day, time(hour, 0))


# ---------- adding it ----------

if __name__ == "__main__":
    #what already exists, so nothing is added twice
    with SessionLocal() as session:
        room_names = set(session.scalars(select(Room.room_name)).all())
        trainer_emails = set(session.scalars(select(Trainer.email)).all())
        member_emails = set(session.scalars(select(Member.email)).all())
        admin_emails = set(session.scalars(select(AdminStaff.email)).all())

        #1. rooms and admins: added straight through the ORM
        for name, capacity in ROOMS:
            if name not in room_names:
                session.add(Room(room_name=name, capacity=capacity))
        for first_name, last_name, email in ADMINS:
            if email not in admin_emails:
                session.add(AdminStaff(first_name=first_name, last_name=last_name, email=email))
        session.commit()

    #2. trainers, and members with a fitness goal and a health metric (through the operations, so every rule is checked)
    for trainer in TRAINERS:
        if trainer[2] not in trainer_emails:
            add_trainer(*trainer)

    for i, member in enumerate(MEMBERS):
        if member[4] not in member_emails:
            member_id = user_registration(*member)
            add_fitness_goal(member_id, "weight loss kg", 3 + i, date.today())
            add_health_metric(member_id, 165 + i * 3, 70 + i * 4, 70 + i)

    #look up the ids
    with SessionLocal() as session:
        trainer_ids = [find_id(session, Trainer.trainer_id, Trainer.email, t[2]) for t in TRAINERS]
        member_ids = [find_id(session, Member.member_id, Member.email, m[4]) for m in MEMBERS]
        admin_ids = [find_id(session, AdminStaff.admin_id, AdminStaff.email, a[2]) for a in ADMINS]
        room_ids = {name: room_id for room_id, name in session.execute(select(Room.room_id, Room.room_name)).all()}
        has_availability = session.scalars(select(TrainerAvailability).where(TrainerAvailability.trainer_id == trainer_ids[0])).first() is not None
        class_names = set(session.scalars(select(GroupClass.class_name)).all())
        members_with_invoices = set(session.scalars(select(Invoice.member_id)).all())

    #3. availability windows and PT sessions: one per trainer over the next 5 days, 10:00-11:00 in PT Room 1
    if not has_availability:
        for i in range(5):
            day = date.today() + timedelta(days=i + 1)
            set_availability(trainer_ids[i], at(day, 9), at(day, 17))
            book_pt_session(member_ids[i], trainer_ids[i], room_ids["PT Room 1"], at(day, 10), at(day, 11))

    #4. group classes: one per trainer, a week from now, with 2 members registered in each
    for i, (name, description, room_name, capacity) in enumerate(CLASSES):
        if name in class_names:
            continue
        day = date.today() + timedelta(days=7 + i)
        #the trainer needs an availability window that covers the class
        set_availability(trainer_ids[i], at(day, 12), at(day, 16))
        class_id = create_group_class(admin_ids[i], trainer_ids[i], room_ids[room_name], name, description,
                                      at(day, 13), at(day, 14), capacity)
        if class_id is not None:
            register_for_class(member_ids[i], class_id)
            register_for_class(member_ids[(i + 1) % len(member_ids)], class_id)

    #5. one invoice per member, with line items and payments
    for i, member_id in enumerate(member_ids):
        if member_id in members_with_invoices:
            continue
        invoice_id = generate_invoice(member_id, admin_ids[i], date.today())
        for service_type, amount in LINE_ITEMS:
            add_line_item(invoice_id, service_type, amount)
        for amount, method in PAYMENTS[i]:
            record_payment(invoice_id, amount, method)

    print("\nsample data ready:")
    print("  5 rooms, 5 admins, 5 trainers, 5 members (each with a fitness goal and a health metric)")
    print("  10 availability windows, 5 PT sessions, 5 group classes, 10 class registrations")
    print("  5 invoices, 15 line items, 5 payments")