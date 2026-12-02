from sqlalchemy import Integer, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship
from database import Base

class Trainer(Base):
    #postgresql table name
    __tablename__= "trainers"
    #table entities
    trainer_id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True )
    first_name: Mapped[str] = mapped_column(Text, nullable=False)
    last_name: Mapped[str] =mapped_column(Text, nullable=False)
    email:Mapped[str] = mapped_column(Text, unique=True, nullable=False)
    phone:Mapped[str] = mapped_column(Text, nullable=False)
    specialization:Mapped[str|None] = mapped_column(Text, nullable=True)

    availability: Mapped[list["TrainerAvailability"]] = relationship("TrainerAvailability", back_populates="trainer", cascade="all, delete-orphan")
    pt_sessions: Mapped[list["PTSession"]] = relationship("PTSession", back_populates="trainer", cascade="all, delete-orphan")
