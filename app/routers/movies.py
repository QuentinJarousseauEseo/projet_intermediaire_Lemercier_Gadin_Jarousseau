from fastapi import APIRouter, Query
from app.schemas import CommonMoviesCountResponse, MovieUpdate
from app.services import mongo_service, neo4j_service

router = APIRouter(prefix="/movies", tags=["Movies"])


@router.get("/")
def get_all_movies():
    """Liste tous les films présents dans MongoDB."""
    return mongo_service.list_all_movies()


@router.get("/search")
def search_movie(
    title: str | None = Query(default=None, description="Nom du film"),
    actor: str | None = Query(default=None, description="Nom de l'acteur"),
):
    """Liste les films correspondant au nom du film ou au nom de l'acteur (MongoDB)."""
    return mongo_service.find_movies(title=title, actor=actor)


@router.patch("/{title}")
def update_movie(title: str, payload: MovieUpdate):
    """Met à jour les informations d'un film identifié par son nom (MongoDB)."""
    return mongo_service.update_movie_by_title(title=title, payload=payload)


@router.get("/common/count", response_model=CommonMoviesCountResponse)
def count_common_movies():
    """Retourne le nombre de films communs entre MongoDB et Neo4j."""
    mongo_titles = mongo_service.get_mongo_movie_titles()
    neo4j_titles = neo4j_service.get_neo4j_movie_titles()
    common = sorted(mongo_titles.intersection(neo4j_titles))
    return CommonMoviesCountResponse(
        common_movies_count=len(common),
        common_titles=common,
    )