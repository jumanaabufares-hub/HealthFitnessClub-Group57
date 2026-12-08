from models.group_class import GroupClass
from models.class_registration import ClassRegistration
#PT session scheduling (member operation)
from datetime import datetime
from sqlalchemy import select
from database import SessionLocal

#importing trainer_operations creates the tables, trigger and index if needed
import app.trainer_operations

from models.member import Member
from models.trainer import Trainer
from models.trainer_availability import TrainerAvailability
from models.room import Room
from models.pt_session import PTSession


#HELPERS

#select all PT sessions that overlap the time window
#ignore_pt_session_id: when rescheduling, don't count the session we're moving as a clash with itself
def overlapping_pt_sessions(start_time, end_time, ignore_pt_session_id=None):
    s = select(PTSession).where(PTSession.start_time < end_time,
                                PTSession.end_time > start_time)
    if ignore_pt_session_id is not None:
        s = s.where(PTSession.pt_session_id != ignore_pt_session_id)
    return s


#ROOM CLASH CHECK (your teammate can import this for room booking)
#true if nothing is booked in this room during the time window
def room_is_free(session, room_id, start_time, end_time, ignore_pt_session_id=None):
    s = overlapping_pt_sessions(start_time, end_time, ignore_pt_session_id).where(PTSession.room_id == room_id)
    if session.scalars(s).first() is not None:
        return False

    #TODO once the GroupClass model is in the repo: also return False if a class uses this room then

    return True


#runs every rule a booking has to pass
#returns None if the booking is valid, or a message saying why it isn't
def check_booking(session, member_id, trainer_id, room_id, start_time, end_time, ignore_pt_session_id=None):
    if end_time <= start_time:
        return "end time must be after start time"
    if start_time < datetime.now():
        return "can't book a session in the past"

    if session.get(Member, member_id) is None:
        return "member not found"
    if session.get(Trainer, trainer_id) is None:
        return "trainer not found"
    if session.get(Room, room_id) is None:
        return "room not found"

    #1. the trainer must have ONE availability window that covers the whole session
    s = select(TrainerAvailability).where(TrainerAvailability.trainer_id == trainer_id,
                                          TrainerAvailability.start_time <= start_time,
                                          TrainerAvailability.end_time >= end_time)
    if session.scalars(s).first() is None:
        return "trainer is not available at that time"

    #2. the trainer can't already have a session then
    s = overlapping_pt_sessions(start_time, end_time, ignore_pt_session_id).where(PTSession.trainer_id == trainer_id)
    if session.scalars(s).first() is not None:
        return "trainer already has a session at that time"

    #3. the room can't already be booked then
    if not room_is_free(session, room_id, start_time, end_time, ignore_pt_session_id):
        return "room is already booked at that time"

    #4. the member can't be in two places at once
    s = overlapping_pt_sessions(start_time, end_time, ignore_pt_session_id).where(PTSession.member_id == member_id)
    if session.scalars(s).first() is not None:
        return "member already has a session at that time"

    # check trainer group class conflicts
    class_overlap = select(GroupClass).where(GroupClass.trainer_id == trainer_id, GroupClass.start_time < end_time, GroupClass.end_time > start_time)

    if session.scalars(class_overlap).first() is not None:
        return "trainer already has a group class at that time"

    # Check room group class overlaps
    room_class_overlap = select(GroupClass).where(GroupClass.room_id == room_id, GroupClass.start_time < end_time, GroupClass.end_time > start_time)

    if session.scalars(room_class_overlap).first() is not None:
        return "room already has a group class at that time"

    # check member group class overlaps
    member_class_overlap = select(GroupClass).join(ClassRegistration, ClassRegistration.class_id == GroupClass.class_id).where(ClassRegistration.member_id == member_id, GroupClass.start_time < end_time, GroupClass.end_time > start_time)

    if session.scalars(member_class_overlap).first() is not None:
        return "member already has a group class at that time"
    #all checks passed
    return None


# operations:

#BOOK: a member books a new PT session with a trainer
#start_time and end_time must be datetime objects, e.g. datetime(2026, 12, 21, 10, 0)
def book_pt_session(member_id, trainer_id, room_id, start_time, end_time):
    with SessionLocal() as session:
        problem = check_booking(session, member_id, trainer_id, room_id, start_time, end_time)
        if problem is not None:
            print("Booking failed:", problem)
            return None

        new_pt_session = PTSession(member_id=member_id,
                                   trainer_id=trainer_id,
                                   room_id=room_id,
                                   start_time=start_time,
                                   end_time=end_time)
        session.add(new_pt_session)
        session.commit()
        return new_pt_session.pt_session_id

#RESCHEDULE: a member moves their own session to a new time (and optionally a new room)
def reschedule_pt_session(pt_session_id, member_id, new_start_time, new_end_time, new_room_id=None):
    with SessionLocal() as session:
        pt = session.get(PTSession, pt_session_id)
        if pt is None:
            print("Reschedule failed: session not found")
            return None
        #a member can only change their own sessions
        if pt.member_id != member_id:
            print("Reschedule failed: this isn't your session")
            return None

        #keep the same room unless a new one is given
        room_id = pt.room_id if new_room_id is None else new_room_id

        #same checks as booking, but ignore this session so it doesn't clash with itself
        problem = check_booking(session, pt.member_id, pt.trainer_id, room_id,
                                new_start_time, new_end_time, ignore_pt_session_id=pt_session_id)
        if problem is not None:
            print("Reschedule failed:", problem)
            return None

        pt.start_time = new_start_time
        pt.end_time = new_end_time
        pt.room_id = room_id
        session.commit()
        return True


#CANCEL: a member cancels their own upcoming session (deletes it)
def cancel_pt_session(pt_session_id, member_id):
    with SessionLocal() as session:
        pt = session.get(PTSession, pt_session_id)
        if pt is None:
            print("Cancel failed: session not found")
            return None
        if pt.member_id != member_id:
            print("Cancel failed: this isn't your session")
            return None
        if pt.start_time < datetime.now():
            print("Cancel failed: this session already happened")
            return None

        session.delete(pt)
        session.commit()
        return True