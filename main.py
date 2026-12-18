
from fastapi import FastAPI, HTTPException
from database import get_connection, create_table
from models import MovieCreate, MovieUpdate

app = FastAPI()


@app.on_event("startup")
def startup():
    create_table()



@app.get("/movies/sort")
def sort_movies(
    sort_by: str = "rating",
    order: str = "desc"
):
    if sort_by not in ["duration", "rating"]:
        raise HTTPException(
            status_code=400,
            detail="Invalid sort_by value"
        )

    if order not in ["asc", "desc"]:
        raise HTTPException(
            status_code=400,
            detail="Invalid order value"
        )

    connection = get_connection()

    movies = connection.execute(
        f"SELECT * FROM movies ORDER BY {sort_by} {order}"
    ).fetchall()

    connection.close()

    return [dict(movie) for movie in movies]









@app.get("/movies")
def get_all_movies():
    connection = get_connection()

    movies = connection.execute(
        "SELECT * FROM movies"
    ).fetchall()

    connection.close()

    return [dict(movie) for movie in movies]




@app.get("/movies/{movie_id}")
def get_movie(movie_id: int):
    connection = get_connection()

    movie = connection.execute(
        "SELECT * FROM movies WHERE movie_id = ?",
        (movie_id,)
    ).fetchone()

    connection.close()

    if movie is None:
        raise HTTPException(
            status_code=404,
            detail="Movie not found"
        )

    return dict(movie)






@app.post("/create_movies", status_code=201)
def create_movie(movie: MovieCreate):
    connection = get_connection()

    existing_movie = connection.execute(
        "SELECT * FROM movies WHERE movie_id = ?",
        (movie.movie_id,)
    ).fetchone()

    if existing_movie:
        connection.close()
        raise HTTPException(
            status_code=400,
            detail="Movie ID already exists"
        )

    connection.execute(
        """
        INSERT INTO movies (movie_id, title, director, genre, duration, rating)
        VALUES (?, ?, ?, ?, ?, ?)
        """,
        (
            movie.movie_id,
            movie.title,
            movie.director,
            movie.genre,
            movie.duration,
            movie.rating
        )
    )

    connection.commit()
    connection.close()

    return {
        "message": "Movie created successfully",
        "movie_id": movie.movie_id
    }







@app.put("/movies/{movie_id}")
def update_movie(movie_id: int, movie: MovieUpdate):
    connection = get_connection()

    existing_movie = connection.execute(
        "SELECT * FROM movies WHERE movie_id = ?",
        (movie_id,)
    ).fetchone()

    if existing_movie is None:
        connection.close()
        raise HTTPException(
            status_code=404,
            detail="Movie not found"
        )

    connection.execute(
        """
        UPDATE movies
        SET title = ?, director = ?, genre = ?, duration = ?, rating = ?
        WHERE movie_id = ?
        """,
        (
            movie.title,
            movie.director,
            movie.genre,
            movie.duration,
            movie.rating,
            movie_id
        )
    )

    connection.commit()
    connection.close()

    return {
        "message": "Movie updated successfully",
        "movie_id": movie_id
    }





@app.delete("/movies/{movie_id}")
def delete_movie(movie_id: int):
    connection = get_connection()

    existing_movie = connection.execute(
        "SELECT * FROM movies WHERE movie_id = ?",
        (movie_id,)
    ).fetchone()

    if existing_movie is None:
        connection.close()
        raise HTTPException(
            status_code=404,
            detail="Movie not found"
        )

    connection.execute(
        "DELETE FROM movies WHERE movie_id = ?",
        (movie_id,)
    )

    connection.commit()
    connection.close()

    return {
        "message": "Movie deleted successfully",
        "movie_id": movie_id
    }