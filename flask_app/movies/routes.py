import base64,io
from io import BytesIO
from flask import Blueprint, render_template, url_for, redirect, request, flash
from flask_login import current_user, login_required

from .. import movie_client
from ..forms import MovieReviewForm, SearchForm, MovieReplyForm
from ..models import User, Review
from ..utils import current_time

movies = Blueprint("movies", __name__)
""" ************ Helper for pictures uses username to get their profile picture************ """
def get_b64_img(username):
    user = User.objects(username=username).first()
    bytes_im = io.BytesIO(user.profile_pic.read())
    image = base64.b64encode(bytes_im.getvalue()).decode()
    return image

""" ************ View functions ************ """


@movies.route("/", methods=["GET", "POST"])
def index():
    form = SearchForm()

    if form.validate_on_submit():
        return redirect(url_for("movies.query_results", query=form.search_query.data))

    return render_template("index.html", form=form)


@movies.route("/search-results/<query>", methods=["GET"])
def query_results(query):
    try:
        results = movie_client.search(query)
    except ValueError as e:
        return render_template("query.html", error_msg=str(e))

    return render_template("query.html", results=results)


@movies.route("/movies/<movie_id>", methods=["GET", "POST"])
def movie_detail(movie_id):
    try:
        result = movie_client.retrieve_movie_by_id(movie_id)
    except ValueError as e:
        return render_template("movie_detail.html", error_msg=str(e))

    form = MovieReviewForm()
    if form.validate_on_submit():
        review = Review(
            commenter=current_user._get_current_object(),
            content=form.text.data,
            date=current_time(),
            imdb_id=movie_id,
            movie_title=result.title,
        )

        review.save()
        flash("Review posted!", "success")

        return redirect(request.path)

    reviews = Review.objects(imdb_id=movie_id, parent_id=None)
    reply_form = MovieReplyForm()
    return render_template(
        "movie_detail.html", form=form, reply_form=reply_form, movie=result, reviews=reviews
    )

@movies.route("/movies/review/<review_id>/reply", methods=["POST"])
@login_required
def reply(review_id):
    parent_review = Review.objects(id=review_id, parent_id=None).first()
    form = MovieReplyForm()

    if not parent_review:
        return redirect(request.referrer or url_for("movies.index"))
    if form.validate_on_submit():
        reply = Review(
            commenter=current_user._get_current_object(),
            content=form.text.data,
            date=current_time(),
            imdb_id=parent_review.imdb_id,
            movie_title=parent_review.movie_title,
            parent_id=parent_review.id,
            image=current_user.image,
        )

        reply.save()

        flash("Reply posted!", "success")

    return redirect(url_for("movies.movie_detail", movie_id=parent_review.imdb_id))

@movies.route("/user/<username>")
def user_detail(username):
    # uncomment to get review image
    # user = find first match in db
    user = User.objects(username=username).first()
    name = user.username if user else None
    img = get_b64_img(user.username) if user else None # use their username for helper function
    err = None if user else "No user found"
    reviews = Review.objects(commenter=user) if user else None

    return render_template("user_detail.html", name=name, reviews=reviews, error=err, image=img)