from ast import List
from datetime import datetime
from sqlalchemy import Integer, Float, DateTime, ForeignKey, func
from sqlalchemy.orm import Mapped, mapped_column, relationship
from database import Base


class HealthMetric(Base):
    __tablename__ ="health_metrics"

    metric_id: Mapped[int]=mapped_column(Integer, primary_key=True, autoincrement=True)

    member_id: Mapped[int]=mapped_column(Integer, ForeignKey("members.member_id"), nullable=False)

    height: Mapped[float| None] = mapped_column(Float, nullable=True)
    weight: Mapped[float|None] = mapped_column(Float, nullable=True)
    heart_rate: Mapped[int|None] = mapped_column(Integer, nullable=True)
    #recorded_date uses server_default=func.now() to automatically records date/time for measurements
    recorded_date: Mapped[datetime] = mapped_column(DateTime, nullable=False, server_default=func.now())
    member: Mapped["Member"]=relationship(back_populates="health_metrics")
