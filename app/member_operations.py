from models.admin_staff import AdminStaff
from models.invoice import Invoice
from models.invoice_line_item import InvoiceLineItem
from models.payment import Payment
#member profile operations
# Base for tables and engine for db connection, sessionLocal for creating sessions
from sqlalchemy.orm import session, selectinload
from database import Base, engine, SessionLocal

#select is needed to read log entries
from sqlalchemy import select

#import models so SQLAlchemy registers their tables
from models.member import Member
from models.fitness_goal import FitnessGoal
from models.health_metric import HealthMetric

#to create tables in postgreSQL:
#Base.metadata.create_all(engine)

# operations:

#create a new user w unique email and basic profile info
def user_registration(first_name, last_name, date_of_birth, gender, email, phone):
    #creating member obj
    new_user=Member(first_name=first_name, 
                    last_name=last_name, 
                    date_of_birth=date_of_birth, 
                    gender=gender, 
                    email=email, 
                    phone=phone)

    with SessionLocal() as session:
        #inser member and save to postgresql
        session.add(new_user)
        session.commit()
        return new_user.member_id


#PROFILE MANAGEMENT
#update member personal details, field can be email, phone, last_name etc
def update_member_profile(member_id, field, new_value):
    with SessionLocal() as session:
        #member obj to retrieve members table with requested id
        member=session.get(Member, member_id)
        #check if member is none
        if member is None:
            return None
        
        fields = {"first_name", "last_name", "date_of_birth", "gender", "email", "phone"}
        
        #check if feild is not found:
        if field not in fields:
            return None

        #update field for member obj
        setattr(member, field, new_value)

        #save 
        session.commit()

        #true when update is successfully made
        return True


#create a fitness_goal
def add_fitness_goal(member_id,goal_type, target_value, start_date):
    with SessionLocal() as session:
        member=session.get(Member, member_id)
        #check if member is none
        if member is None:
            return f"Member {member_id} not found"

        new_fitness_goal=FitnessGoal(member_id=member_id,
                                     goal_type=goal_type,
                                     target_value=target_value,
                                     start_date=start_date)
        session.add(new_fitness_goal)
        session.commit()
        return new_fitness_goal.goal_id

#update fitness_goal
def update_fitness_goal(goal_id, field, new_value):
    with SessionLocal() as session:
        #goal obj to retrieve fitness_goal table with requested id
        goal=session.get(FitnessGoal, goal_id)
        #check if goal is none
        if goal is None:
            return None
        
        fields = {"goal_type", "target_value", "start_date", "achieved_date", "goal_status"}
        
        #check if feild is not found:
        if field not in fields:
            return None

        #update field for goal obj
        setattr(goal, field, new_value)

        #save changes
        session.commit()

        #true when update is successfully made
        return True

#input new health_metric
def add_health_metric(member_id, height, weight, heart_rate):
     with SessionLocal() as session:
        member=session.get(Member, member_id)
        #check if member is not found
        if member is None:
            return None

        new_health_metric=HealthMetric(member_id=member_id,
                                     height=height,
                                     weight=weight,
                                     heart_rate=heart_rate)
        if height <= 0 or weight <= 0:
         return "Height and weight must be greater than 0"

        if heart_rate <= 0:
            return "Heart rate must be greater than 0"
        session.add(new_health_metric)
        session.commit()
        return new_health_metric.metric_id

#log multiple metric entries (time stamped)
def health_history(member_id):
    with SessionLocal() as session:
        #select entries from health metrics where member id is requested + sort date oldest to most recent
        s=select(HealthMetric).where(HealthMetric.member_id==member_id).order_by(HealthMetric.recorded_date)

        #list of all entries
        return session.scalars(s).all()


#tests
if __name__ == "__main__":
    from sqlalchemy.orm import configure_mappers

    configure_mappers()
    print("ORM relationships configured successfully!")

    with SessionLocal() as session:
        member = session.scalar(
            select(Member)
            .options(selectinload(Member.fitness_goals))
            .limit(1)
        )

        if member:
            print("Member:", member.first_name)
            print("Fitness Goals:", member.fitness_goals)
            print("Health Metrics:", member.health_metrics)
            print("Invoices:", member.invoices)

            for invoice in member.invoices:
                print("Line Items:", invoice.line_items)
                print("Payments:", invoice.payments)
        else:
            print("No members found.")
'''
if __name__ == "__main__":
    member_id = user_registration(
        "Jumana",
        "ab",
        "2005-05-05",
        "female",
        "j.ab@example.com",
        "6133166316"
    )

    print("user added with member ID:", member_id)


if __name__ == "__main__":
    result = update_member_profile(1, "last_name", "abufares")
    print("last name update:", result)


if __name__ == "__main__":
    goal_id = add_fitness_goal(1, "muscle gain %", 7.10,"2026-11-28")

    print("fitness goal added for  ID:", goal_id)


if __name__ == "__main__":
    goal_update = update_fitness_goal(1, "target_value", 10)
    print("Goal updated:", goal_update)


if __name__ == "__main__":
    metric_id = add_health_metric(1,165, 65, 80)
    print("added health metric ID:", metric_id)
'''