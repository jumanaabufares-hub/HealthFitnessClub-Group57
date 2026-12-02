from datetime import date
from sqlalchemy import Integer, Text, Date
from sqlalchemy.orm import Mapped, mapped_column, relationship
from database import Base


class Member(Base):
    #postgresql table name
    __tablename__= "members"
    #table entities 
    member_id: Mapped[int]=mapped_column(Integer, primary_key=True, autoincrement=True )
    first_name: Mapped[str]=mapped_column(Text, nullable=False)
    last_name: Mapped[str]=mapped_column(Text, nullable=False)
    date_of_birth: Mapped[date]=mapped_column(Date, nullable=False)
    gender:Mapped[str|None]=mapped_column(Text, nullable=True)
    email:Mapped[str]=mapped_column(Text, unique=True, nullable=False)
    phone:Mapped[str]=mapped_column(Text, nullable=False)
    
    #relationships(one to many)
    fitness_goals: Mapped[list["FitnessGoal"]] = relationship(back_populates="member")
    health_metrics: Mapped[list["HealthMetric"]] = relationship(back_populates="member")
    invoices: Mapped[list["Invoice"]] = relationship(back_populates="member")


    