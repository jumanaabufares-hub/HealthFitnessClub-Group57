
# Room and group class operations

from datetime import datetime
from sqlalchemy import select, func
from sqlalchemy.exc import IntegrityError

from database import SessionLocal

# Import the models used by these operations
from models.member import Member
from models.admin_staff import AdminStaff
from models.room import Room
from models.trainer import Trainer
from models.trainer_availability import TrainerAvailability
from models.group_class import GroupClass
from models.class_registration import ClassRegistration
from models.pt_session import PTSession


# Check whether a room is available
def room_is_free(session, room_id, start_time, end_time):

    # Check for overlapping PT sessions
    pt_query = select(PTSession).where(
        PTSession.room_id == room_id,
        PTSession.start_time < end_time,
        PTSession.end_time > start_time
    )

    if session.scalars(pt_query).first():
        return False

    # Check for overlapping group classes
    class_query = select(GroupClass).where(
        GroupClass.room_id == room_id,
        GroupClass.start_time < end_time,
        GroupClass.end_time > start_time
    )

    return session.scalars(class_query).first() is None


# ADMIN: Create a group class and reserve its room
def create_group_class(admin_id, trainer_id, room_id, class_name,
                       description, start_time, end_time, capacity):

    # Check that the class time is valid
    if end_time <= start_time or start_time < datetime.now():
        print("Booking failed: invalid class time")
        return None

    with SessionLocal() as session:

        # Check that the admin exists
        if session.get(AdminStaff, admin_id) is None:
            print("Booking failed: admin not found")
            return None

        # Check that the trainer exists
        if session.get(Trainer, trainer_id) is None:
            print("Booking failed: trainer not found")
            return None

        # Check that the room exists
        room = session.get(Room, room_id)

        if room is None:
            print("Booking failed: room not found")
            return None

        # Check that the class fits in the room
        if capacity <= 0 or capacity > room.capacity:
            print("Booking failed: invalid capacity")
            return None

        # Check that the room is available
        if not room_is_free(session, room_id, start_time, end_time):
            print("Booking failed: room is already booked")
            return None

        # Check that the trainer is available
        availability = select(TrainerAvailability).where(
            TrainerAvailability.trainer_id == trainer_id,
            TrainerAvailability.start_time <= start_time,
            TrainerAvailability.end_time >= end_time
        )

        if session.scalars(availability).first() is None:
            print("Booking failed: trainer is not available")
            return None

        # Check that the trainer has no overlapping PT session
        pt_conflict = select(PTSession).where(
            PTSession.trainer_id == trainer_id,
            PTSession.start_time < end_time,
            PTSession.end_time > start_time
        )

        # Check that the trainer has no other group class
        class_conflict = select(GroupClass).where(
            GroupClass.trainer_id == trainer_id,
            GroupClass.start_time < end_time,
            GroupClass.end_time > start_time
        )

        if session.scalars(pt_conflict).first() or session.scalars(class_conflict).first():
            print("Booking failed: trainer is already busy")
            return None

        # Create the group class
        new_class = GroupClass(
            admin_id=admin_id,
            trainer_id=trainer_id,
            room_id=room_id,
            class_name=class_name,
            description=description,
            start_time=start_time,
            end_time=end_time,
            capacity=capacity
        )

        session.add(new_class)
        session.commit()

        print("Group class created successfully!")
        return new_class.class_id


# ADMIN: View all group classes
def view_group_classes():

    with SessionLocal() as session:
        query = select(GroupClass).order_by(GroupClass.start_time)
        return session.scalars(query).all()


# ADMIN: Update a group class
def update_group_class(class_id, class_name=None, description=None,
                       start_time=None, end_time=None, capacity=None):

    with SessionLocal() as session:

        # Find the class
        group_class = session.get(GroupClass, class_id)

        if group_class is None:
            print("Update failed: class not found")
            return False

        # Use the existing values when no changes are provided
        new_start = start_time or group_class.start_time
        new_end = end_time or group_class.end_time
        new_capacity = capacity if capacity is not None else group_class.capacity

        # Check the new schedule
        if new_end <= new_start or new_start < datetime.now():
            print("Update failed: invalid class time")
            return False

        # Check room capacity
        room = session.get(Room, group_class.room_id)

        if new_capacity <= 0 or new_capacity > room.capacity:
            print("Update failed: invalid capacity")
            return False
        # Check capacity not less than registrations
        registered_count = session.scalar( select(func.count())
                                          .select_from(ClassRegistration)
                                          .where(ClassRegistration.class_id == class_id))
        if new_capacity < registered_count:
            print("Update failed: capacity is below registered members")
            return False

        # Check for room conflicts, excluding this class
        room_conflict = select(GroupClass).where(
            GroupClass.room_id == group_class.room_id,
            GroupClass.class_id != class_id,
            GroupClass.start_time < new_end,
            GroupClass.end_time > new_start
        )

        pt_conflict = select(PTSession).where(
            PTSession.room_id == group_class.room_id,
            PTSession.start_time < new_end,
            PTSession.end_time > new_start
        )

        if session.scalars(room_conflict).first() or session.scalars(pt_conflict).first():
            print("Update failed: room is already booked")
            return False
        # check trainer availability
        availability = select(TrainerAvailability).where(TrainerAvailability.trainer_id == group_class.trainer_id, TrainerAvailability.start_time <= new_start, TrainerAvailability.end_time >= new_end)

        if session.scalars(availability).first() is None:
            print("Update failed: trainer is not available")
            return False

        # check overlapping group classes for the trainer
        trainer_conflict = select(GroupClass).where(GroupClass.trainer_id == group_class.trainer_id, GroupClass.class_id != class_id, GroupClass.start_time < new_end, GroupClass.end_time > new_start)

        # check overlapping PT sessions for the trainer
        trainer_pt_conflict = select(PTSession).where(PTSession.trainer_id == group_class.trainer_id, PTSession.start_time < new_end, PTSession.end_time > new_start)

        if session.scalars(trainer_conflict).first() or session.scalars(trainer_pt_conflict).first():
            print("Update failed: trainer is already busy")
            return False
        # Apply the changes
        if class_name is not None:
            group_class.class_name = class_name

        if description is not None:
            group_class.description = description

        group_class.start_time = new_start
        group_class.end_time = new_end
        group_class.capacity = new_capacity

        session.commit()

        print("Group class updated successfully!")
        return True


# ADMIN: Cancel a group class
def cancel_group_class(class_id):

    with SessionLocal() as session:

        # Find the class
        group_class = session.get(GroupClass, class_id)

        if group_class is None:
            print("Cancellation failed: class not found")
            return False

        # Remove registrations before deleting the class
        registrations = select(ClassRegistration).where(
            ClassRegistration.class_id == class_id
        )

        for registration in session.scalars(registrations).all():
            session.delete(registration)

        session.delete(group_class)
        session.commit()

        print("Group class cancelled successfully!")
        return True


# MEMBER: Register for a group class
def register_for_class(member_id, class_id):

    with SessionLocal() as session:

        # Check that the member exists
        if session.get(Member, member_id) is None:
            print("Registration failed: member not found")
            return None

        # Check that the class exists
        group_class = session.get(GroupClass, class_id)

        if group_class is None:
            print("Registration failed: class not found")
            return None

        # Members cannot register after the class starts
        if group_class.start_time <= datetime.now():
            print("Registration failed: class has already started")
            return None

        # Check for an existing registration
        existing = select(ClassRegistration).where(
            ClassRegistration.member_id == member_id,
            ClassRegistration.class_id == class_id
        )

        if session.scalars(existing).first():
            print("Registration failed: already registered")
            return None

        # Count current registrations
        registrations = select(ClassRegistration).where(
            ClassRegistration.class_id == class_id
        )

        current_count = len(session.scalars(registrations).all())

        # Check whether the class is full
        if current_count >= group_class.capacity:
            print("Registration failed: class is full")
            return None

        # Check for overlapping PT sessions
        pt_conflict = select(PTSession).where(
            PTSession.member_id == member_id,
            PTSession.start_time < group_class.end_time,
            PTSession.end_time > group_class.start_time
        )

        if session.scalars(pt_conflict).first():
            print("Registration failed: member has a PT session")
            return None

        # Check for another overlapping group class registration
        class_conflict = (
            select(ClassRegistration)
            .join(GroupClass)
            .where(
                ClassRegistration.member_id == member_id,
                GroupClass.start_time < group_class.end_time,
                GroupClass.end_time > group_class.start_time
            )
        )

        if session.scalars(class_conflict).first():
            print("Registration failed: member has another class")
            return None

        # Create the registration
        registration = ClassRegistration(
            member_id=member_id,
            class_id=class_id
        )

        session.add(registration)

        # Save the registration
        try:
            session.commit()
        except IntegrityError:
            session.rollback()
            print("Registration failed: duplicate registration")
            return None

        print("Registration successful!")
        return registration.registration_id
    # ADMIN: Add an administrative staff member
def add_admin(first_name, last_name, email):

    # Check that the required fields are filled in
    if not first_name or not last_name or not email:
        print("Add admin failed: first name, last name and email are required")
        return None

    with SessionLocal() as session:

        # Check that the email is not already used
        existing = select(AdminStaff).where(AdminStaff.email == email)

        if session.scalars(existing).first():
            print("Add admin failed: email already registered")
            return None

        new_admin = AdminStaff(first_name=first_name, last_name=last_name, email=email)
        session.add(new_admin)
        session.commit()

        print("Admin added successfully!")
        return new_admin.admin_id
