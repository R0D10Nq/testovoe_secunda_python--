from __future__ import annotations

from sqlalchemy import CheckConstraint, ForeignKey, Integer, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base


class Activity(Base):
    __tablename__ = "activities"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    name: Mapped[str] = mapped_column(String(100), nullable=False, index=True)
    parent_id: Mapped[int | None] = mapped_column(ForeignKey("activities.id", ondelete="SET NULL"), nullable=True)
    level: Mapped[int] = mapped_column(Integer, nullable=False, default=1)

    __table_args__ = (
        CheckConstraint("level >= 1 AND level <= 3", name="ck_activities_level_range"),
    )

    parent: Mapped["Activity"] = relationship(
        lambda: Activity,
        remote_side=lambda: Activity.id,
        back_populates="children",
    )
    children: Mapped[list["Activity"]] = relationship(
        lambda: Activity,
        back_populates="parent",
        cascade="all, delete-orphan",
    )

    organizations: Mapped[list["Organization"]] = relationship(
        secondary="organization_activities", back_populates="activities"
    )
