from datetime import date
from sqlalchemy import Integer,ForeignKey, Text, Float, Date 
from sqlalchemy.orm import Mapped, mapped_column, relationship
from database import Base


class FitnessGoal(Base):
    __tablename__ = "fitness_goals"

    goal_id:Mapped[int]=mapped_column(Integer, primary_key=True, autoincrement=True)
    
    member_id:Mapped[int]=mapped_column(Integer, ForeignKey("members.member_id"), nullable=False)
    
    goal_type: Mapped[str]=mapped_column(Text, nullable=False)
    target_value:Mapped[float]=mapped_column(Float, nullable=False)
    
    start_date:Mapped[date]=mapped_column(Date, nullable=False)
    achieved_date:Mapped[date|None]=mapped_column(Date, nullable=True)
    
    goal_status:Mapped[str]=mapped_column(Text, nullable=False, default="In Progress")
    member: Mapped["Member"] = relationship(back_populates="fitness_goals")
