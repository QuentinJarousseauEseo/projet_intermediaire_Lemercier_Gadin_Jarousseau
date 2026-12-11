from fastapi import HTTPException, status
from app.config import settings
from app.database import db_manager


def get_neo4j_movie_titles() -> set[str]:
    if db_manager.neo4j_driver is None:
        raise RuntimeError("Neo4j n'est pas connecté.")

    query = "MATCH (m:Movie) WHERE m.title IS NOT NULL RETURN DISTINCT m.title AS title"
    records, _, _ = db_manager.neo4j_driver.execute_query(
        query,
        database_=settings.neo4j_database,
    )
    return {
        record["title"].strip().lower()
        for record in records
        if isinstance(record["title"], str) and record["title"].strip()
    }


def get_users_who_rated_movie(movie_title: str) -> list[str]:
    if db_manager.neo4j_driver is None:
        raise RuntimeError("Neo4j n'est pas connecté.")

    query = """
    MATCH (u:User)-[:RATED]->(m:Movie)
    WHERE toLower(trim(m.title)) = toLower(trim($movie_title))
    RETURN DISTINCT u.name AS user_name
    ORDER BY user_name
    """
    records, _, _ = db_manager.neo4j_driver.execute_query(
        query,
        parameters_={"movie_title": movie_title},
        database_=settings.neo4j_database,
    )
    return [record["user_name"] for record in records if record["user_name"]]


def get_user_rated_movies(user_name: str) -> dict:
    if db_manager.neo4j_driver is None:
        raise RuntimeError("Neo4j n'est pas connecté.")

    query = """
    OPTIONAL MATCH (u:User)
    WHERE toLower(trim(u.name)) = toLower(trim($user_name))
    OPTIONAL MATCH (u)-[:RATED]->(m:Movie)
    RETURN u IS NOT NULL AS user_exists,
           collect(DISTINCT m.title) AS movies
    """
    records, _, _ = db_manager.neo4j_driver.execute_query(
        query,
        parameters_={"user_name": user_name},
        database_=settings.neo4j_database,
    )

    if not records or not records[0]["user_exists"]:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Utilisateur '{user_name}' introuvable dans Neo4j.",
        )

    movies = sorted([title for title in records[0]["movies"] if title])
    return {
        "user": user_name,
        "rated_movies_count": len(movies),
        "rated_movies": movies,
    }