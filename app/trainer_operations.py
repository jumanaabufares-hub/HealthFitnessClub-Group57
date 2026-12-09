#trainer operations
from datetime import datetime
from sqlalchemy import select, func, text, literal_column, Text, Index
from sqlalchemy.exc import DBAPIError
from sqlalchemy.orm import joinedload
from database import Base, engine, SessionLocal

#import models so SQLAlchemy registers their tables
from models.member import Member
from models.fitness_goal import FitnessGoal
from models.health_metric import HealthMetric
from models.trainer import Trainer
from models.trainer_availability import TrainerAvailability
from models.room import Room
from models.pt_session import PTSession
from models.group_class import GroupClass

#to create tables in postgreSQL:
Base.metadata.create_all(engine)

#TRIGGER (raw SQL, because the ORM can't create triggers)

#trigger function: runs before every insert/update on trainer_availability
#and stops it if the trainer already has a window that overlaps the new one
OVERLAP_FUNCTION_SQL = """
CREATE OR REPLACE FUNCTION check_availability_overlap() RETURNS trigger AS $$
DECLARE
    clash RECORD;
BEGIN
    SELECT start_time, end_time INTO clash
    FROM trainer_availability
    WHERE trainer_id = NEW.trainer_id
      AND start_time < NEW.end_time
      AND end_time > NEW.start_time
      AND NOT (TG_OP = 'UPDATE' AND trainer_id = OLD.trainer_id AND start_time = OLD.start_time)
    LIMIT 1;

    IF FOUND THEN
        RAISE EXCEPTION USING MESSAGE = 'overlaps existing slot ' || clash.start_time || ' to ' || clash.end_time;
    END IF;

    RETURN NEW;
END;
$$ LANGUAGE plpgsql;
"""

#attach the function to the table
OVERLAP_TRIGGER_SQL = """
CREATE OR REPLACE TRIGGER trg_availability_no_overlap
BEFORE INSERT OR UPDATE ON trainer_availability
FOR EACH ROW EXECUTE FUNCTION check_availability_overlap();
"""

#"OR REPLACE" makes this safe to run every time
with engine.begin() as connection:
    connection.execute(text(OVERLAP_FUNCTION_SQL))
    connection.execute(text(OVERLAP_TRIGGER_SQL))


#INDEX for member lookup, built by SQLAlchemy (no raw SQL)
#same expression member_lookup searches on: lower(first_name || ' ' || last_name)
name_index = Index(
    "idx_members_full_name_lower",
    func.lower(Member.first_name + literal_column("' '", Text) + Member.last_name).label("full_name_lower"),
    postgresql_ops={"full_name_lower": "text_pattern_ops"},
)
#checkfirst=True: only create it if it doesn't exist yet
name_index.create(engine, checkfirst=True)



#HELPERS

#add a trainer (used by the sample data script, not one of the graded operations)
def add_trainer(first_name, last_name, email, phone, specialization=None):
    new_trainer = Trainer(first_name=first_name,
                          last_name=last_name,
                          email=email,
                          phone=phone,
                          specialization=specialization)
    with SessionLocal() as session:
        session.add(new_trainer)
        session.commit()
        return new_trainer.trainer_id


#true if the trainer has any PT session or group class inside this time window
def has_sessions_in_window(session, trainer_id, start_time, end_time):
    s = select(PTSession).where(PTSession.trainer_id == trainer_id,
                                PTSession.start_time < end_time,
                                PTSession.end_time > start_time)
    c = select(GroupClass).where(GroupClass.trainer_id == trainer_id,
                                 GroupClass.start_time < end_time,
                                 GroupClass.end_time > start_time)
    return session.scalars(s).first() is not None or session.scalars(c).first() is not None


# operations:

#SET AVAILABILITY (add): save a new window. the trigger refuses overlaps
def set_availability(trainer_id, start_time, end_time):

    if end_time <= start_time:
        print("Availability failed: end time must be after start time")
        return None

    with SessionLocal() as session:
        if session.get(Trainer, trainer_id) is None:
            print("Availability failed: trainer not found")
            return None

        new_slot = TrainerAvailability(trainer_id=trainer_id,
                                       start_time=start_time,
                                       end_time=end_time)
        session.add(new_slot)
        try:
            session.commit()
        except DBAPIError as error:
            #the trigger said no: undo and show its message
            session.rollback()
            print("Availability failed:", error.orig.diag.message_primary)
            return None

        return True

#SET AVAILABILITY (update): move an existing window to new times
def update_availability(trainer_id, old_start_time, new_start_time, new_end_time):
    if new_end_time <= new_start_time:
        print("Update failed: end time must be after start time")
        return None

    with SessionLocal() as session:
        #composite key: look the window up by (trainer_id, start_time)
        slot = session.get(TrainerAvailability, (trainer_id, old_start_time))
        if slot is None:
            print("Update failed: window not found")
            return None

        #don't move a window that already has sessions booked in it
        if has_sessions_in_window(session, trainer_id, slot.start_time, slot.end_time):
            print("Update failed: this window has booked sessions or classes, cancel them first")
            return None

        slot.start_time = new_start_time
        slot.end_time = new_end_time
        try:
            session.commit()
        except DBAPIError as error:
            session.rollback()
            print("Update failed:", error.orig.diag.message_primary)
            return None

        return True


#SET AVAILABILITY (remove): delete a window
def remove_availability(trainer_id, start_time):
    with SessionLocal() as session:
        slot = session.get(TrainerAvailability, (trainer_id, start_time))
        if slot is None:
            print("Remove failed: window not found")
            return None

        if has_sessions_in_window(session, trainer_id, slot.start_time, slot.end_time):
            print("Remove failed: this window has booked sessions or classes, cancel them first")
            return None

        session.delete(slot)
        session.commit()
        return True

#SCHEDULE VIEW: the trainer's upcoming PT sessions, earliest first
#SCHEDULE VIEW: the trainer's upcoming PT sessions and group classes, earliest first
def view_trainer_schedule(trainer_id):
    with SessionLocal() as session:
        if session.get(Trainer, trainer_id) is None:
            return None

        #joinedload = EAGER loading: fetch each session's member and room in the same query
        s = (select(PTSession)
             .options(joinedload(PTSession.member), joinedload(PTSession.room))
             .where(PTSession.trainer_id == trainer_id,
                    PTSession.start_time >= datetime.now()))

        #each entry is (start time, text) so PT sessions and classes can be sorted together
        schedule = []
        for pt in session.scalars(s).all():
            schedule.append((pt.start_time, f"{pt.start_time:%a %b %d %H:%M}-{pt.end_time:%H:%M}  PT session with "
                                            f"{pt.member.first_name} {pt.member.last_name} in {pt.room.room_name}"))

        #upcoming group classes this trainer teaches
        c = (select(GroupClass)
             .options(joinedload(GroupClass.room))
             .where(GroupClass.trainer_id == trainer_id,
                    GroupClass.start_time >= datetime.now()))
        for gc in session.scalars(c).all():
            schedule.append((gc.start_time, f"{gc.start_time:%a %b %d %H:%M}-{gc.end_time:%H:%M}  Group class "
                                            f"'{gc.class_name}' in {gc.room.room_name}"))

        #earliest first
        schedule.sort(key=lambda item: item[0])
        return [text for start, text in schedule]

#MEMBER LOOKUP: search the trainer's OWN clients by name (any capitals)
#shows each one's current goal and latest metric. read-only: no add, no commit
def member_lookup(trainer_id, search_name):
    #"ALEX" -> "alex%" = names that start with what was typed
    pattern = search_name.strip().lower() + "%"

    #same expression as the index so we can use the index: lower(first_name || ' ' || last_name)
    full_name = func.lower(Member.first_name + literal_column("' '", Text) + Member.last_name)

    with SessionLocal() as session:
        if session.get(Trainer, trainer_id) is None:
            return None

        #only members who have booked a PT session with this trainer
        s = (select(Member)
             .join(PTSession, PTSession.member_id == Member.member_id)
             .where(PTSession.trainer_id == trainer_id, full_name.like(pattern))
             .distinct()
             .order_by(Member.last_name, Member.first_name))

        results = []
        for member in session.scalars(s).all():
            #current goal = newest goal that is still in progress
            g = (select(FitnessGoal)
                 .where(FitnessGoal.member_id == member.member_id, FitnessGoal.goal_status == "In Progress")
                 .order_by(FitnessGoal.start_date.desc()))
            goal = session.scalars(g).first()

            #last metric = newest health metric entry
            m = (select(HealthMetric)
                 .where(HealthMetric.member_id == member.member_id)
                 .order_by(HealthMetric.recorded_date.desc()))
            metric = session.scalars(m).first()

            results.append({
                "name": member.first_name + " " + member.last_name,
                "current_goal": None if goal is None else f"{goal.goal_type} (target {goal.target_value})",
                "last_metric": None if metric is None else f"weight {metric.weight}, heart rate {metric.heart_rate}, on {metric.recorded_date:%Y-%m-%d}",
            })

        #empty list = no client with that name
        return results