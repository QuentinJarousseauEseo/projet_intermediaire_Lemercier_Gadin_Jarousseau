from fastapi import APIRouter, Path
from app.schemas import MovieRatersResponse, UserRatingsResponse
from app.services import neo4j_service

router = APIRouter(tags=["Ratings (Neo4j)"])


@router.get("/movies/{movie_title}/raters", response_model=MovieRatersResponse)
def list_users_who_rated_movie(
    movie_title: str = Path(..., description="Nom du film"),
):
    """Liste les utilisateurs ayant noté un film donné (Neo4j)."""
    users = neo4j_service.get_users_who_rated_movie(movie_title=movie_title)
    return MovieRatersResponse(movie=movie_title, users=users)


@router.get("/users/{user_name}/ratings", response_model=UserRatingsResponse)
def get_user_ratings_summary(
    user_name: str = Path(..., description="Nom de l'utilisateur"),
):
    """Retourne un utilisateur, le nombre de films notés et la liste de ces films (Neo4j)."""
    return neo4j_service.get_user_rated_movies(user_name=user_name)