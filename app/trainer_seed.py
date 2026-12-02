#sample data for the trainer part: 5 rows in each table. safe to run more than once
#run from the project root:   python3 -m app.trainer_seed
from datetime import date, datetime, time, timedelta
from sqlalchemy import select
from database import SessionLocal

from app.member_operations import user_registration, add_fitness_goal, add_health_metric
from app.trainer_operations import add_trainer, set_availability
from app.pt_session_operations import book_pt_session

from models.member import Member
from models.trainer import Trainer
from models.trainer_availability import TrainerAvailability
from models.room import Room

TRAINERS = [
    ("Sam", "Lee", "sam.lee@example.com", "6131110001", "strength"),
    ("Dana", "Kim", "dana.kim@example.com", "6131110002", "cardio"),
    ("Priya", "Patel", "priya.patel@example.com", "6131110003", "yoga"),
    ("Marcus", "Brown", "marcus.brown@example.com", "6131110004", "boxing"),
    ("Elena", "Rossi", "elena.rossi@example.com", "6131110005", "mobility"),
]

ROOMS = [("Studio A", 20), ("Studio B", 15), ("Spin Room", 25), ("PT Room 1", 3), ("PT Room 2", 3)]

MEMBERS = [
    ("Alex", "Smith", date(1998, 3, 14), "male", "alex.smith@example.com", "6132220001"),
    ("Jordan", "Taylor", date(2001, 7, 2), "female", "jordan.taylor@example.com", "6132220002"),
    ("Chris", "Nguyen", date(1995, 11, 23), "male", "chris.nguyen@example.com", "6132220003"),
    ("Maya", "Haddad", date(2003, 1, 9), "female", "maya.haddad@example.com", "6132220004"),
    ("Omar", "Ali", date(1999, 5, 30), "male", "omar.ali@example.com", "6132220005"),
]


if __name__ == "__main__":
    #rooms: added straight through the ORM
    with SessionLocal() as session:
        room_names = set(session.scalars(select(Room.room_name)).all())
        trainer_emails = set(session.scalars(select(Trainer.email)).all())
        member_emails = set(session.scalars(select(Member.email)).all())

        for name, capacity in ROOMS:
            if name not in room_names:
                session.add(Room(room_name=name, capacity=capacity))
        session.commit()

    #trainers and members: added with the operations, so every rule is checked
    for trainer in TRAINERS:
        if trainer[2] not in trainer_emails:
            add_trainer(*trainer)

    for i, member in enumerate(MEMBERS):
        if member[4] not in member_emails:
            member_id = user_registration(*member)
            add_fitness_goal(member_id, "weight loss kg", 3 + i, date.today())
            add_health_metric(member_id, 165 + i * 3, 70 + i * 4, 70 + i)

    #look up the ids just added
    with SessionLocal() as session:
        trainer_ids = [session.scalars(select(Trainer.trainer_id).where(Trainer.email == t[2])).one() for t in TRAINERS]
        member_ids = [session.scalars(select(Member.member_id).where(Member.email == m[4])).one() for m in MEMBERS]
        pt_room_id = session.scalars(select(Room.room_id).where(Room.room_name == "PT Room 1")).one()
        already_added = session.scalars(select(TrainerAvailability).where(TrainerAvailability.trainer_id == trainer_ids[0])).first() is not None

    #one availability window and one PT session per trainer, over the next 5 days
    if already_added:
        print("availability and sessions were already added, skipping them")
    else:
        for i in range(5):
            day = date.today() + timedelta(days=i + 1)
            set_availability(trainer_ids[i], datetime.combine(day, time(9, 0)), datetime.combine(day, time(17, 0)))
            book_pt_session(member_ids[i], trainer_ids[i], pt_room_id,
                            datetime.combine(day, time(10, 0)), datetime.combine(day, time(11, 0)))

    print("sample data ready: 5 trainers, 5 rooms, 5 members, 5 availability windows, 5 PT sessions")