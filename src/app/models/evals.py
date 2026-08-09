from app import db

class Evals(db.Model):

    id = db.Column(db.Integer, primary_key=True)