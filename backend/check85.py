from database import SessionLocal, Article

db = SessionLocal()
a = db.query(Article).filter(Article.id==85).first()
print(f"Image URL: '{a.image_url}'")
print(f"Image URL repr: {repr(a.image_url)}")
print(f"Image URL length: {len(a.image_url) if a.image_url else 0}")
db.close()
