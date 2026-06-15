from pydantic import BaseModel,Field,field_validator

import datetime

import uuid

from typing import Any, Dict, List,Optional,Tuple,Union

import re

class CalendarEvents(BaseModel):
    user_id: int
    event_title: str
    event_date: str
    event_time: Optional[str]=None
    occasion_type: Optional[str]=None
    dress_code: Optional[str]=None
    linked_outfit_id: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadCalendarEvents(BaseModel):
    user_id: int
    event_title: str
    event_date: str
    event_time: Optional[str]=None
    occasion_type: Optional[str]=None
    dress_code: Optional[str]=None
    linked_outfit_id: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class DailyOutfitSuggestions(BaseModel):
    user_id: int
    outfit_id: int
    suggestion_date: str
    weather_snapshot: Optional[str]=None
    calendar_event_context: Optional[str]=None
    was_accepted: int
    created_at_dt: Optional[Any]=None


class ReadDailyOutfitSuggestions(BaseModel):
    user_id: int
    outfit_id: int
    suggestion_date: str
    weather_snapshot: Optional[str]=None
    calendar_event_context: Optional[str]=None
    was_accepted: int
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class OutfitItems(BaseModel):
    outfit_id: int
    wardrobe_item_id: int


class ReadOutfitItems(BaseModel):
    outfit_id: int
    wardrobe_item_id: int
    class Config:
        from_attributes = True


class Outfits(BaseModel):
    user_id: int
    occasion_label: Optional[str]=None
    weather_context: Optional[str]=None
    worn_date: Optional[str]=None
    is_favorite: int
    source: str
    avatar_preview_url: Optional[str]=None
    notes: Optional[str]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadOutfits(BaseModel):
    user_id: int
    occasion_label: Optional[str]=None
    weather_context: Optional[str]=None
    worn_date: Optional[str]=None
    is_favorite: int
    source: str
    avatar_preview_url: Optional[str]=None
    notes: Optional[str]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Profiles(BaseModel):
    user_id: int
    display_name: str
    height_cm: Optional[Union[int, float]]=None
    body_type: Optional[str]=None
    location_city: Optional[str]=None
    style_preferences: Optional[str]=None
    subscription_tier: str
    avatar_image_url: Optional[str]=None
    front_photo_url: Optional[str]=None
    side_photo_url: Optional[str]=None
    updated_at_dt: Optional[Any]=None


class ReadProfiles(BaseModel):
    user_id: int
    display_name: str
    height_cm: Optional[Union[int, float]]=None
    body_type: Optional[str]=None
    location_city: Optional[str]=None
    style_preferences: Optional[str]=None
    subscription_tier: str
    avatar_image_url: Optional[str]=None
    front_photo_url: Optional[str]=None
    side_photo_url: Optional[str]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class ShoppingGuardChecks(BaseModel):
    user_id: int
    scanned_item_photo_url: Optional[str]=None
    scanned_item_description: Optional[str]=None
    similar_item_ids: Optional[str]=None
    similarity_score: Optional[float]=None
    decision: Optional[str]=None
    created_at_dt: Optional[Any]=None


class ReadShoppingGuardChecks(BaseModel):
    user_id: int
    scanned_item_photo_url: Optional[str]=None
    scanned_item_description: Optional[str]=None
    similar_item_ids: Optional[str]=None
    similarity_score: Optional[float]=None
    decision: Optional[str]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class StyleInsights(BaseModel):
    user_id: int
    snapshot_date: str
    total_items: int
    active_items_count: int
    utilization_rate: Optional[float]=None
    most_worn_item_id: Optional[Union[int, float]]=None
    least_worn_item_id: Optional[Union[int, float]]=None
    total_wardrobe_value: Optional[float]=None
    insights_json: Optional[str]=None
    created_at_dt: Optional[Any]=None


class ReadStyleInsights(BaseModel):
    user_id: int
    snapshot_date: str
    total_items: int
    active_items_count: int
    utilization_rate: Optional[float]=None
    most_worn_item_id: Optional[Union[int, float]]=None
    least_worn_item_id: Optional[Union[int, float]]=None
    total_wardrobe_value: Optional[float]=None
    insights_json: Optional[str]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class TripPackedItems(BaseModel):
    trip_id: int
    wardrobe_item_id: int
    is_checked: int


class ReadTripPackedItems(BaseModel):
    trip_id: int
    wardrobe_item_id: int
    is_checked: int
    class Config:
        from_attributes = True


class Trips(BaseModel):
    user_id: int
    destination: str
    start_date: str
    end_date: str
    activities: Optional[str]=None
    day_outfit_plan: Optional[str]=None
    is_packed: int
    weather_forecast: Optional[str]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadTrips(BaseModel):
    user_id: int
    destination: str
    start_date: str
    end_date: str
    activities: Optional[str]=None
    day_outfit_plan: Optional[str]=None
    is_packed: int
    weather_forecast: Optional[str]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Users(BaseModel):
    email: str
    password: str
    created_at_dt: Optional[Any]=None


class ReadUsers(BaseModel):
    email: str
    password: str
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class WardrobeItems(BaseModel):
    user_id: int
    photo_url: Optional[str]=None
    item_name: str
    category: str
    color_tags: Optional[str]=None
    pattern: Optional[str]=None
    occasion_tags: Optional[str]=None
    season_tags: Optional[str]=None
    brand: Optional[str]=None
    purchase_price: Optional[float]=None
    times_worn: int
    last_worn_date: Optional[str]=None
    is_active: int
    ai_generated_tags: Optional[str]=None
    care_instructions: Optional[str]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadWardrobeItems(BaseModel):
    user_id: int
    photo_url: Optional[str]=None
    item_name: str
    category: str
    color_tags: Optional[str]=None
    pattern: Optional[str]=None
    occasion_tags: Optional[str]=None
    season_tags: Optional[str]=None
    brand: Optional[str]=None
    purchase_price: Optional[float]=None
    times_worn: int
    last_worn_date: Optional[str]=None
    is_active: int
    ai_generated_tags: Optional[str]=None
    care_instructions: Optional[str]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True




class PostPlatformAuthPackageMaysonAuthUserLogin(BaseModel):
    email: str = Field(..., max_length=100)
    password: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



class PostOutfitItems(BaseModel):
    outfit_id: int = Field(...)
    wardrobe_item_id: int = Field(...)

    class Config:
        from_attributes = True



class PutOutfitItemsId(BaseModel):
    id: str = Field(..., max_length=100)
    outfit_id: int = Field(...)
    wardrobe_item_id: int = Field(...)

    class Config:
        from_attributes = True



class PostTrips(BaseModel):
    user_id: int = Field(...)
    destination: str = Field(..., max_length=150)
    start_date: str = Field(..., max_length=100)
    end_date: str = Field(..., max_length=100)
    activities: Optional[str]=None
    day_outfit_plan: Optional[str]=None
    is_packed: int = Field(...)
    weather_forecast: Optional[str]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostDailyOutfitSuggestions(BaseModel):
    user_id: Union[int, float] = Field(...)
    outfit_id: Union[int, float] = Field(...)
    suggestion_date: str = Field(..., max_length=100)
    weather_snapshot: Optional[str]=None
    calendar_event_context: Optional[str]=None
    was_accepted: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutDailyOutfitSuggestionsId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Union[int, float] = Field(...)
    outfit_id: Union[int, float] = Field(...)
    suggestion_date: str = Field(..., max_length=100)
    weather_snapshot: Optional[str]=None
    calendar_event_context: Optional[str]=None
    was_accepted: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutTripsId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: int = Field(...)
    destination: str = Field(..., max_length=150)
    start_date: str = Field(..., max_length=100)
    end_date: str = Field(..., max_length=100)
    activities: Optional[str]=None
    day_outfit_plan: Optional[str]=None
    is_packed: int = Field(...)
    weather_forecast: Optional[str]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostTripPackedItems(BaseModel):
    trip_id: int = Field(...)
    wardrobe_item_id: int = Field(...)
    is_checked: int = Field(...)

    class Config:
        from_attributes = True



class PostWardrobeItems(BaseModel):
    user_id: Union[int, float] = Field(...)
    photo_url: Optional[str]=None
    item_name: str = Field(..., max_length=150)
    category: str = Field(..., max_length=50)
    color_tags: Optional[str]=None
    pattern: Optional[str]=None
    occasion_tags: Optional[str]=None
    season_tags: Optional[str]=None
    brand: Optional[str]=None
    purchase_price: Optional[Any]=None
    times_worn: Union[int, float] = Field(...)
    last_worn_date: Optional[str]=None
    is_active: Union[int, float] = Field(...)
    ai_generated_tags: Optional[str]=None
    care_instructions: Optional[str]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutWardrobeItemsId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Union[int, float] = Field(...)
    photo_url: Optional[str]=None
    item_name: str = Field(..., max_length=150)
    category: str = Field(..., max_length=50)
    color_tags: Optional[str]=None
    pattern: Optional[str]=None
    occasion_tags: Optional[str]=None
    season_tags: Optional[str]=None
    brand: Optional[str]=None
    purchase_price: Optional[Any]=None
    times_worn: Union[int, float] = Field(...)
    last_worn_date: Optional[str]=None
    is_active: Union[int, float] = Field(...)
    ai_generated_tags: Optional[str]=None
    care_instructions: Optional[str]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostShoppingGuardChecks(BaseModel):
    user_id: Union[int, float] = Field(...)
    scanned_item_photo_url: Optional[str]=None
    scanned_item_description: Optional[str]=None
    similar_item_ids: Optional[str]=None
    similarity_score: Optional[Any]=None
    decision: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutShoppingGuardChecksId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Union[int, float] = Field(...)
    scanned_item_photo_url: Optional[str]=None
    scanned_item_description: Optional[str]=None
    similar_item_ids: Optional[str]=None
    similarity_score: Optional[Any]=None
    decision: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutTripPackedItemsId(BaseModel):
    id: str = Field(..., max_length=100)
    trip_id: Union[int, float] = Field(...)
    wardrobe_item_id: Union[int, float] = Field(...)
    is_checked: Union[int, float] = Field(...)

    class Config:
        from_attributes = True



class PostProfiles(BaseModel):
    user_id: Union[int, float] = Field(...)
    display_name: str = Field(..., max_length=100)
    height_cm: Optional[Union[int, float]]=None
    body_type: Optional[str]=None
    location_city: Optional[str]=None
    style_preferences: Optional[str]=None
    subscription_tier: str = Field(..., max_length=20)
    avatar_image_url: Optional[str]=None
    front_photo_url: Optional[str]=None
    side_photo_url: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostCalendarEvents(BaseModel):
    user_id: Union[int, float] = Field(...)
    event_title: str = Field(..., max_length=255)
    event_date: str = Field(..., max_length=100)
    event_time: Optional[str]=None
    occasion_type: Optional[str]=None
    dress_code: Optional[str]=None
    linked_outfit_id: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutCalendarEventsId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Union[int, float] = Field(...)
    event_title: str = Field(..., max_length=255)
    event_date: str = Field(..., max_length=100)
    event_time: Optional[str]=None
    occasion_type: Optional[str]=None
    dress_code: Optional[str]=None
    linked_outfit_id: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutProfilesId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Union[int, float] = Field(...)
    display_name: str = Field(..., max_length=100)
    height_cm: Optional[Union[int, float]]=None
    body_type: Optional[str]=None
    location_city: Optional[str]=None
    style_preferences: Optional[str]=None
    subscription_tier: str = Field(..., max_length=20)
    avatar_image_url: Optional[str]=None
    front_photo_url: Optional[str]=None
    side_photo_url: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostUsers(BaseModel):
    email: str = Field(..., max_length=255)
    password: str = Field(..., max_length=255)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutUsersId(BaseModel):
    id: str = Field(..., max_length=100)
    email: str = Field(..., max_length=255)
    password: str = Field(..., max_length=255)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostStyleInsights(BaseModel):
    user_id: Union[int, float] = Field(...)
    snapshot_date: str = Field(..., max_length=100)
    total_items: Union[int, float] = Field(...)
    active_items_count: Union[int, float] = Field(...)
    utilization_rate: Optional[Any]=None
    most_worn_item_id: Optional[Union[int, float]]=None
    least_worn_item_id: Optional[Union[int, float]]=None
    total_wardrobe_value: Optional[Any]=None
    insights_json: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutStyleInsightsId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Union[int, float] = Field(...)
    snapshot_date: str = Field(..., max_length=100)
    total_items: Union[int, float] = Field(...)
    active_items_count: Union[int, float] = Field(...)
    utilization_rate: Optional[Any]=None
    most_worn_item_id: Optional[Union[int, float]]=None
    least_worn_item_id: Optional[Union[int, float]]=None
    total_wardrobe_value: Optional[Any]=None
    insights_json: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostOutfits(BaseModel):
    user_id: Union[int, float] = Field(...)
    occasion_label: Optional[str]=None
    weather_context: Optional[str]=None
    worn_date: Optional[str]=None
    is_favorite: Union[int, float] = Field(...)
    source: str = Field(..., max_length=30)
    avatar_preview_url: Optional[str]=None
    notes: Optional[str]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutOutfitsId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Union[int, float] = Field(...)
    occasion_label: Optional[str]=None
    weather_context: Optional[str]=None
    worn_date: Optional[str]=None
    is_favorite: Union[int, float] = Field(...)
    source: str = Field(..., max_length=30)
    avatar_preview_url: Optional[str]=None
    notes: Optional[str]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostPlatformAuthPackageMaysonAuthUserRegister(BaseModel):
    email: str = Field(..., max_length=100)
    password: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



# Query Parameter Validation Schemas

class GetOutfitItemsIdQueryParams(BaseModel):
    """Query parameter validation for get_outfit_items_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteOutfitItemsIdQueryParams(BaseModel):
    """Query parameter validation for delete_outfit_items_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetDailyOutfitSuggestionsIdQueryParams(BaseModel):
    """Query parameter validation for get_daily_outfit_suggestions_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetTripsIdQueryParams(BaseModel):
    """Query parameter validation for get_trips_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteDailyOutfitSuggestionsIdQueryParams(BaseModel):
    """Query parameter validation for delete_daily_outfit_suggestions_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteTripsIdQueryParams(BaseModel):
    """Query parameter validation for delete_trips_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetWardrobeItemsIdQueryParams(BaseModel):
    """Query parameter validation for get_wardrobe_items_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetProfilesIdQueryParams(BaseModel):
    """Query parameter validation for get_profiles_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetTripPackedItemsIdQueryParams(BaseModel):
    """Query parameter validation for get_trip_packed_items_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteWardrobeItemsIdQueryParams(BaseModel):
    """Query parameter validation for delete_wardrobe_items_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetShoppingGuardChecksIdQueryParams(BaseModel):
    """Query parameter validation for get_shopping_guard_checks_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteShoppingGuardChecksIdQueryParams(BaseModel):
    """Query parameter validation for delete_shopping_guard_checks_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteTripPackedItemsIdQueryParams(BaseModel):
    """Query parameter validation for delete_trip_packed_items_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetCalendarEventsIdQueryParams(BaseModel):
    """Query parameter validation for get_calendar_events_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetUsersIdQueryParams(BaseModel):
    """Query parameter validation for get_users_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteProfilesIdQueryParams(BaseModel):
    """Query parameter validation for delete_profiles_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteUsersIdQueryParams(BaseModel):
    """Query parameter validation for delete_users_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetStyleInsightsIdQueryParams(BaseModel):
    """Query parameter validation for get_style_insights_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetOutfitsIdQueryParams(BaseModel):
    """Query parameter validation for get_outfits_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteCalendarEventsIdQueryParams(BaseModel):
    """Query parameter validation for delete_calendar_events_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteOutfitsIdQueryParams(BaseModel):
    """Query parameter validation for delete_outfits_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteStyleInsightsIdQueryParams(BaseModel):
    """Query parameter validation for delete_style_insights_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True
