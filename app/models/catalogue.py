"""A seller listing identifies one exact product variant."""

from datetime import datetime

from sqlalchemy import Boolean, CheckConstraint, Computed, ForeignKey, String, Text, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship, validates

from app.database import db
from .common import UTCDateTime, optional_url, required_text, utc_now


class Product(db.Model):
    __tablename__ = "products"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(Text)
    category: Mapped[str] = mapped_column(Text)
    name_key: Mapped[str] = mapped_column(Text, Computed("lower(name)", persisted=True), index=True)
    category_key: Mapped[str] = mapped_column(
        Text, Computed("lower(category)", persisted=True), index=True
    )
    description: Mapped[str | None] = mapped_column(Text)
    brand: Mapped[str | None] = mapped_column(String(120))
    image_url: Mapped[str | None] = mapped_column(Text)
    is_active: Mapped[bool] = mapped_column(Boolean(create_constraint=True), default=True)
    created_at: Mapped[datetime] = mapped_column(UTCDateTime(), default=utc_now)
    updated_at: Mapped[datetime] = mapped_column(UTCDateTime(), default=utc_now, onupdate=utc_now)
    variants: Mapped[list["Variant"]] = relationship(back_populates="product", passive_deletes="all")

    __table_args__ = (
        CheckConstraint("length(trim(name)) > 0", name="ck_product_name"),
        CheckConstraint("length(trim(category)) > 0", name="ck_product_category"),
        CheckConstraint("updated_at >= created_at", name="ck_product_timestamps"),
    )

    @validates("name", "category")
    def validate_text(self, key, value):
        return required_text(value)

    @validates("image_url")
    def validate_url(self, key, value):
        return optional_url(value)


class Variant(db.Model):
    __tablename__ = "variants"

    id: Mapped[int] = mapped_column(primary_key=True)
    product_id: Mapped[int] = mapped_column(ForeignKey("products.id", ondelete="RESTRICT"))
    variant_key: Mapped[str] = mapped_column(String(160))
    attributes: Mapped[dict] = mapped_column(db.JSON, default=dict)
    product: Mapped[Product] = relationship(back_populates="variants")
    listings: Mapped[list["Listing"]] = relationship(back_populates="variant", passive_deletes="all")

    __table_args__ = (
        UniqueConstraint("product_id", "variant_key", name="uq_product_variant"),
        CheckConstraint("length(trim(variant_key)) > 0", name="ck_variant_key"),
    )

    @validates("variant_key")
    def validate_key(self, key, value):
        return required_text(value)


class Seller(db.Model):
    __tablename__ = "sellers"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(180))
    website_url: Mapped[str | None] = mapped_column(Text)
    is_active: Mapped[bool] = mapped_column(Boolean(create_constraint=True), default=True)
    created_at: Mapped[datetime] = mapped_column(UTCDateTime(), default=utc_now)
    listings: Mapped[list["Listing"]] = relationship(back_populates="seller", passive_deletes="all")

    __table_args__ = (CheckConstraint("length(trim(name)) > 0", name="ck_seller_name"),)

    @validates("name")
    def validate_name(self, key, value):
        return required_text(value)

    @validates("website_url")
    def validate_url(self, key, value):
        return optional_url(value)


class Listing(db.Model):
    __tablename__ = "listings"

    id: Mapped[int] = mapped_column(primary_key=True)
    variant_id: Mapped[int] = mapped_column(ForeignKey("variants.id", ondelete="RESTRICT"), index=True)
    seller_id: Mapped[int] = mapped_column(ForeignKey("sellers.id", ondelete="RESTRICT"))
    seller_sku: Mapped[str] = mapped_column(String(180))
    canonical_url: Mapped[str | None] = mapped_column(Text, unique=True)
    is_active: Mapped[bool] = mapped_column(Boolean(create_constraint=True), default=True)
    variant: Mapped[Variant] = relationship(back_populates="listings")
    seller: Mapped[Seller] = relationship(back_populates="listings")
    observations = relationship("PriceObservation", back_populates="listing", passive_deletes="all",
                                order_by="PriceObservation.observed_at")

    __table_args__ = (
        UniqueConstraint("seller_id", "seller_sku", name="uq_listing_seller_sku"),
        CheckConstraint("length(trim(seller_sku)) > 0", name="ck_listing_sku"),
    )

    @validates("seller_sku")
    def validate_sku(self, key, value):
        return required_text(value)

    @validates("canonical_url")
    def validate_url(self, key, value):
        return optional_url(value)
