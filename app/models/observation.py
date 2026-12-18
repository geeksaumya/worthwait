"""Historical amounts in integer INR paise, one active point per listing instant."""

from datetime import datetime

from sqlalchemy import BigInteger, CheckConstraint, ForeignKey, Index, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship, validates

from app.database import db
from .catalogue import Listing
from .common import UTCDateTime, required_text, utc_now
from .provenance import Administrator, Source


class PriceObservation(db.Model):
    __tablename__ = "price_observations"

    id: Mapped[int] = mapped_column(primary_key=True)
    listing_id: Mapped[int] = mapped_column(ForeignKey("listings.id", ondelete="RESTRICT"))
    source_id: Mapped[int] = mapped_column(ForeignKey("sources.id", ondelete="RESTRICT"), index=True)
    price_paise: Mapped[int] = mapped_column(BigInteger)
    mrp_paise: Mapped[int | None] = mapped_column(BigInteger)
    shipping_paise: Mapped[int | None] = mapped_column(BigInteger)
    currency: Mapped[str] = mapped_column(String(3), default="INR")
    price_basis: Mapped[str] = mapped_column(String(24), default="excluding_shipping")
    availability: Mapped[str] = mapped_column(String(16), default="unknown")
    observed_at: Mapped[datetime] = mapped_column(UTCDateTime())
    created_at: Mapped[datetime] = mapped_column(UTCDateTime(), default=utc_now)
    invalidated_at: Mapped[datetime | None] = mapped_column(UTCDateTime())
    invalidated_by_id: Mapped[int | None] = mapped_column(
        ForeignKey("administrators.id", ondelete="RESTRICT")
    )
    invalidation_reason: Mapped[str | None] = mapped_column(Text)

    listing: Mapped[Listing] = relationship(back_populates="observations")
    source: Mapped[Source] = relationship()
    invalidated_by: Mapped[Administrator | None] = relationship()

    __table_args__ = (
        CheckConstraint("price_paise > 0", name="ck_price_positive"),
        CheckConstraint("mrp_paise >= 0", name="ck_mrp_nonnegative"),
        CheckConstraint("shipping_paise >= 0", name="ck_shipping_nonnegative"),
        # SQLite integer affinity alone permits fractional and nonnumeric values.
        CheckConstraint(
            "typeof(price_paise) = 'integer' AND typeof(mrp_paise) IN ('null', 'integer') "
            "AND typeof(shipping_paise) IN ('null', 'integer')",
            name="ck_sqlite_integer_paise",
        ).ddl_if(dialect="sqlite"),
        CheckConstraint("currency = 'INR'", name="ck_observation_currency"),
        CheckConstraint("price_basis IN ('excluding_shipping', 'including_shipping')",
                        name="ck_price_basis"),
        CheckConstraint("availability IN ('in_stock', 'out_of_stock', 'unknown')",
                        name="ck_availability"),
        CheckConstraint("observed_at <= created_at", name="ck_observation_time"),
        CheckConstraint(
            "(invalidated_at IS NULL AND invalidated_by_id IS NULL AND invalidation_reason IS NULL) "
            "OR (invalidated_at IS NOT NULL AND invalidated_at >= created_at "
            "AND invalidated_by_id IS NOT NULL AND invalidation_reason IS NOT NULL "
            "AND length(trim(invalidation_reason)) > 0)",
            name="ck_observation_invalidation",
        ),
        Index("ix_listing_observed_at", "listing_id", "observed_at"),
        Index("uq_current_observation", "listing_id", "currency", "price_basis", "observed_at",
              unique=True, sqlite_where=invalidated_at.is_(None),
              postgresql_where=invalidated_at.is_(None)),
    )

    @validates("price_paise", "mrp_paise", "shipping_paise")
    def validate_paise(self, key, value):
        if value is None and key != "price_paise":
            return None
        minimum = 1 if key == "price_paise" else 0
        if type(value) is not int or not minimum <= value <= 2**63 - 1:
            raise ValueError(f"{key} requires integer paise in range.")
        return value

    def invalidate(self, actor: Administrator, reason: str) -> None:
        if self.invalidated_at is not None:
            raise ValueError("This observation is already invalidated.")
        if not actor.is_active:
            raise ValueError("An active administrator is required.")
        self.invalidation_reason = required_text(reason)
        self.invalidated_by = actor
        self.invalidated_at = utc_now()


class ObservationRecorder(db.Model):
    """The operator who entered a measurement, independent of any later correction."""

    __tablename__ = "observation_recorders"

    observation_id: Mapped[int] = mapped_column(
        ForeignKey("price_observations.id", ondelete="RESTRICT"), primary_key=True
    )
    admin_id: Mapped[int] = mapped_column(ForeignKey("administrators.id", ondelete="RESTRICT"))
