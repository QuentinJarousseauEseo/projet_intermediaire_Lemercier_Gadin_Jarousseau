from typing import Any
from pydantic import BaseModel, Field


class MovieUpdate(BaseModel):
    year: int | None = None
    genre: str | None = None
    director: str | None = None
    actors: list[str] | None = None
    extra_fields: dict[str, Any] | None = Field(
        default=None,
        description="Champs supplémentaires optionnels à mettre à jour",
    )


class CommonMoviesCountResponse(BaseModel):
    common_movies_count: int
    common_titles: list[str]


class MovieRatersResponse(BaseModel):
    movie: str
    users: list[str]


class UserRatingsResponse(BaseModel):
    user: str
    rated_movies_count: int
    rated_movies: list[str]