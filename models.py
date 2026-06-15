from sqlalchemy.ext.declarative import as_declarative, declared_attr
from sqlalchemy.orm import class_mapper
import uuid
from datetime import datetime
from decimal import Decimal

from sqlalchemy import Column, Integer, String, Boolean, DateTime, Time, Float, Text, ForeignKey, JSON, Numeric, Date, \
    TIMESTAMP, UUID, LargeBinary, text as text_sql, Interval
from sqlalchemy.types import Enum
from sqlalchemy.ext.declarative import declarative_base


@as_declarative()
class Base:
    id: int
    __name__: str

    # Auto-generate table name if not provided
    @declared_attr
    def __tablename__(cls):
        return cls.__name__.lower()

    # Generic to_dict() method
    def to_dict(self):
        """
        Converts the SQLAlchemy model instance to a dictionary, ensuring UUID fields are converted to strings.
        """
        result = {}
        for column in class_mapper(self.__class__).columns:
            value = getattr(self, column.key)
                # Handle UUID fields
            if isinstance(value, uuid.UUID):
                value = str(value)
            # Handle datetime fields
            elif isinstance(value, datetime):
                value = value.isoformat()  # Convert to ISO 8601 string
            # Handle Decimal fields
            elif isinstance(value, Decimal):
                value = float(value)

            result[column.key] = value
        return result




class CalendarEvents(Base):
    __tablename__ = "calendar_events"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer)
    event_title = Column(String)
    event_date = Column(String)
    event_time = Column(String, nullable=True)
    occasion_type = Column(String, nullable=True)
    dress_code = Column(String, nullable=True)
    linked_outfit_id = Column(Integer, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    updated_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class DailyOutfitSuggestions(Base):
    __tablename__ = "daily_outfit_suggestions"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer)
    outfit_id = Column(Integer)
    suggestion_date = Column(String)
    weather_snapshot = Column(String, nullable=True)
    calendar_event_context = Column(String, nullable=True)
    was_accepted = Column(Integer)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class OutfitItems(Base):
    __tablename__ = "outfit_items"

    id = Column(Integer, primary_key=True, autoincrement=True)
    outfit_id = Column(Integer)
    wardrobe_item_id = Column(Integer)


class Outfits(Base):
    __tablename__ = "outfits"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer)
    occasion_label = Column(String, nullable=True)
    weather_context = Column(String, nullable=True)
    worn_date = Column(String, nullable=True)
    is_favorite = Column(Integer)
    source = Column(String)
    avatar_preview_url = Column(String, nullable=True)
    notes = Column(String, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    updated_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class Profiles(Base):
    __tablename__ = "profiles"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer)
    display_name = Column(String)
    height_cm = Column(Integer, nullable=True)
    body_type = Column(String, nullable=True)
    location_city = Column(String, nullable=True)
    style_preferences = Column(String, nullable=True)
    subscription_tier = Column(String)
    avatar_image_url = Column(String, nullable=True)
    front_photo_url = Column(String, nullable=True)
    side_photo_url = Column(String, nullable=True)
    updated_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class ShoppingGuardChecks(Base):
    __tablename__ = "shopping_guard_checks"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer)
    scanned_item_photo_url = Column(String, nullable=True)
    scanned_item_description = Column(String, nullable=True)
    similar_item_ids = Column(String, nullable=True)
    similarity_score = Column(Float, nullable=True)
    decision = Column(String, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class StyleInsights(Base):
    __tablename__ = "style_insights"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer)
    snapshot_date = Column(String)
    total_items = Column(Integer)
    active_items_count = Column(Integer)
    utilization_rate = Column(Float, nullable=True)
    most_worn_item_id = Column(Integer, nullable=True)
    least_worn_item_id = Column(Integer, nullable=True)
    total_wardrobe_value = Column(Float, nullable=True)
    insights_json = Column(String, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class TripPackedItems(Base):
    __tablename__ = "trip_packed_items"

    id = Column(Integer, primary_key=True, autoincrement=True)
    trip_id = Column(Integer)
    wardrobe_item_id = Column(Integer)
    is_checked = Column(Integer)


class Trips(Base):
    __tablename__ = "trips"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer)
    destination = Column(String)
    start_date = Column(String)
    end_date = Column(String)
    activities = Column(String, nullable=True)
    day_outfit_plan = Column(String, nullable=True)
    is_packed = Column(Integer)
    weather_forecast = Column(String, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    updated_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class Users(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, autoincrement=True)
    email = Column(String)
    password = Column(String)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class WardrobeItems(Base):
    __tablename__ = "wardrobe_items"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer)
    photo_url = Column(String, nullable=True)
    item_name = Column(String)
    category = Column(String)
    color_tags = Column(String, nullable=True)
    pattern = Column(String, nullable=True)
    occasion_tags = Column(String, nullable=True)
    season_tags = Column(String, nullable=True)
    brand = Column(String, nullable=True)
    purchase_price = Column(Float, nullable=True)
    times_worn = Column(Integer)
    last_worn_date = Column(String, nullable=True)
    is_active = Column(Integer)
    ai_generated_tags = Column(String, nullable=True)
    care_instructions = Column(String, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    updated_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


