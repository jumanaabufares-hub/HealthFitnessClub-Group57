#group class registration (member operation)
#the registration logic lives in room_class_operations.py;
#this file makes it available in the Member menu
from app.room_class_operations import register_for_class


#MEMBER: register for a group class (checks capacity, duplicates and schedule clashes)
def register_for_group_class(member_id, class_id):
    return register_for_class(member_id, class_id)