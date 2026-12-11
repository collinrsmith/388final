from flask_login import UserMixin
from datetime import datetime
from . import db, login_manager
import base64


# TODO: implement
@login_manager.user_loader
def load_user(user_id):
    return User.objects(username=user_id).first()

# TODO: implement fields
class User(db.Document, UserMixin):
    username = db.StringField(required=True, unique=True, min_length=1, max_length=40)
    email = db.EmailField(required=True, unique=True)
    password = db.StringField(required=True)
    profile_pic = db.ImageField()

    # Returns unique string identifying our object
    def get_id(self):
        return self.username
    def get_image(self):
        if not self.profile_pic:
            return None
        return base64.b64encode(self.profile_pic.read()).decode("utf-8")


# TODO: implement fields
class Review(db.Document):
    commenter = db.ReferenceField(User)
    content = db.StringField(required=True, min_length=5, max_length=500)
    date = db.StringField(required=True)
    imdb_id = db.StringField(required=True, min_length=9, max_length=9)
    movie_title = db.StringField(required=True, min_length=1, max_length=100)
    image = db.StringField()
    parent_id = db.ObjectIdField(default=None)

    @property
    def replies(self):
        return Review.objects(parent_id=self.id)