"""Request bodies, validated automatically by FastAPI + Pydantic."""
from typing import Literal

from pydantic import BaseModel, Field, field_validator

from .seed_data import ALLERGY_OPTIONS


def _clean_email(v: str) -> str:
    v = v.strip().lower()
    local, _, domain = v.partition("@")
    if not local or "." not in domain or " " in v:
        raise ValueError("Enter a valid email address.")
    return v


class RegisterIn(BaseModel):
    name: str = Field(min_length=2, max_length=60)
    email: str = Field(min_length=5, max_length=120)
    password: str = Field(min_length=8, max_length=72)

    @field_validator("email")
    @classmethod
    def email_format(cls, v: str) -> str:
        return _clean_email(v)

    @field_validator("password")
    @classmethod
    def strong_password(cls, v: str) -> str:
        if not any(ch.isdigit() for ch in v) or not any(ch.isalpha() for ch in v):
            raise ValueError("Password needs at least one letter and one number.")
        return v


class LoginIn(BaseModel):
    email: str
    password: str


class QuestionnaireIn(BaseModel):
    skin_feel: Literal["oily_all_over", "oily_tzone", "tight_dry", "comfortable"]
    breakouts: Literal["never", "sometimes", "often"]
    dry_patches: Literal["never", "sometimes", "often"]
    dark_spots: Literal["none", "some", "many"]
    sensitive: bool = False
    allergies: list[str] = []
    pregnant: bool = False
    climate: Literal["hot_humid", "hot_dry", "moderate", "cold"] = "hot_humid"
    sun_exposure: Literal["low", "medium", "high"] = "medium"
    budget: Literal["low", "medium", "high"] = "medium"

    @field_validator("allergies")
    @classmethod
    def known_allergies(cls, v: list[str]) -> list[str]:
        unknown = [a for a in v if a not in ALLERGY_OPTIONS]
        if unknown:
            raise ValueError(f"Unknown allergy option(s): {', '.join(unknown)}")
        return sorted(set(v))


class IngredientIn(BaseModel):
    name: str = Field(min_length=2, max_length=80)
    category: Literal["cleanser", "treatment", "moisturizer", "sunscreen"]
    function: str = Field(min_length=3, max_length=200)
    concerns: list[Literal["acne", "dryness", "pigmentation", "oiliness", "sensitivity", "general"]] = Field(min_length=1)
    skin_types: list[Literal["oily", "dry", "normal", "combination"]] = Field(min_length=1)
    allergy_tags: list[str] = []
    conflicts: list[str] = []
    time_of_day: Literal["AM", "PM", "AM/PM"]
    strength: Literal["gentle", "active"] = "gentle"

    @field_validator("allergy_tags")
    @classmethod
    def known_tags(cls, v: list[str]) -> list[str]:
        unknown = [a for a in v if a not in ALLERGY_OPTIONS]
        if unknown:
            raise ValueError(f"Unknown allergy tag(s): {', '.join(unknown)}")
        return v


class UserStatusIn(BaseModel):
    is_active: bool


class ContactIn(BaseModel):
    name: str = Field(min_length=2, max_length=80)
    email: str = Field(min_length=5, max_length=120)
    topic: Literal["general", "support", "partnership", "feedback", "privacy"] = "general"
    message: str = Field(min_length=10, max_length=2000)

    @field_validator("email")
    @classmethod
    def email_format(cls, v: str) -> str:
        return _clean_email(v)


class NewsletterIn(BaseModel):
    email: str = Field(min_length=5, max_length=120)

    @field_validator("email")
    @classmethod
    def email_format(cls, v: str) -> str:
        return _clean_email(v)


class ReadIn(BaseModel):
    is_read: bool


class DemoIn(BaseModel):
    """Input of the public "try the engine" demo on the Features page (no account, nothing is saved)."""
    skin_type: Literal["oily", "dry", "normal", "combination"] = "combination"
    concerns: list[Literal["acne", "dryness", "pigmentation"]] = []
    allergies: list[str] = []
    sensitive: bool = False
    pregnant: bool = False
    budget: Literal["low", "medium", "high"] = "medium"
