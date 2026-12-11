import re
from typing import Any
from fastapi import HTTPException, status
from app.database import db_manager
from app.schemas import MovieUpdate


def _serialize_movie(doc: dict[str, Any]) -> dict[str, Any]:
    doc["id"] = str(doc.pop("_id"))
    return doc


def list_all_movies() -> list[dict[str, Any]]:
    collection = db_manager.get_movies_collection()
    return [_serialize_movie(doc) for doc in collection.find({})]


def find_movies(
    title: str | None = None,
    actor: str | None = None,
) -> list[dict[str, Any]]:
    if not title and not actor:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Fournissez au moins le paramètre 'title' ou 'actor'.",
        )

    collection = db_manager.get_movies_collection()
    filters: list[dict[str, Any]] = []

    if title:
        filters.append({"title": {"$regex": f"^{re.escape(title)}$", "$options": "i"}})
    if actor:
        filters.append({"actors": {"$regex": f"^{re.escape(actor)}$", "$options": "i"}})

    query = filters[0] if len(filters) == 1 else {"$and": filters}
    return [_serialize_movie(doc) for doc in collection.find(query)]


def update_movie_by_title(title: str, payload: MovieUpdate) -> dict[str, Any]:
    collection = db_manager.get_movies_collection()
    update_data: dict[str, Any] = {}

    for field in ("year", "genre", "director", "actors"):
        value = getattr(payload, field)
        if value is not None:
            update_data[field] = value

    if payload.extra_fields:
        for key, value in payload.extra_fields.items():
            if key not in {"_id", "title"}:
                update_data[key] = value

    if not update_data:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Aucune information à mettre à jour n'a été fournie.",
        )

    result = collection.find_one_and_update(
        {"title": {"$regex": f"^{re.escape(title)}$", "$options": "i"}},
        {"$set": update_data},
        return_document=True,
    )

    if not result:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Film '{title}' introuvable dans MongoDB.",
        )

    return _serialize_movie(result)


def get_mongo_movie_titles() -> set[str]:
    collection = db_manager.get_movies_collection()
    cursor = collection.find({}, {"title": 1, "_id": 0})
    return {
        doc["title"].strip().lower()
        for doc in cursor
        if isinstance(doc.get("title"), str) and doc["title"].strip()
    }