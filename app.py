from flask import Flask, jsonify, request, render_template
from flask_sqlalchemy import SQLAlchemy
from flask_restful import Resource, Api
from flask_cors import CORS

app = Flask(__name__)
CORS(app)
api = Api(app)

# ---------------- DB Setup ----------------
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///books.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
db = SQLAlchemy(app)

# ---------------- Models ----------------
class Book(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    author = db.Column(db.String(120), nullable=False)
    year = db.Column(db.Integer, nullable=True)

    def as_dict(self):
        return {"id": self.id, "title": self.title, "author": self.author, "year": self.year}

# ---------------- Initialize DB ----------------
with app.app_context():
    db.create_all()

# ---------------- API Resources ----------------
class BookListResource(Resource):
    def get(self):
        author_filter = request.args.get("author")
        if author_filter:
            books = Book.query.filter(Book.author.ilike(f"%{author_filter}%")).all()
        else:
            books = Book.query.all()
        return [b.as_dict() for b in books]

    def post(self):
        data = request.get_json()
        if not data or not data.get("title") or not data.get("author"):
            return {"error": "Title and author are required"}, 400
        book = Book(title=data["title"], author=data["author"], year=data.get("year"))
        db.session.add(book)
        db.session.commit()
        return book.as_dict(), 201

class BookResource(Resource):
    def get(self, book_id):
        book = Book.query.get_or_404(book_id)
        return book.as_dict()

    def put(self, book_id):
        book = Book.query.get_or_404(book_id)
        data = request.get_json()
        if "title" in data:
            book.title = data["title"]
        if "author" in data:
            book.author = data["author"]
        if "year" in data:
            book.year = data["year"]
        db.session.commit()
        return book.as_dict()

    def delete(self, book_id):
        book = Book.query.get_or_404(book_id)
        db.session.delete(book)
        db.session.commit()
        return {"message": "Book deleted"}

# ---------------- Add Resources ----------------
api.add_resource(BookListResource, "/books")
api.add_resource(BookResource, "/books/<int:book_id>")

# ---------------- Frontend ----------------
@app.route("/")
def home():
    return render_template("index.html")

# ---------------- Run App ----------------
if __name__ == "__main__":
    app.run(debug=False)
