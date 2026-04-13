from database import SessionLocal, Article

db = SessionLocal()

# Get a few articles WITH images that work, and the new one
print("=== Working articles (older ones) ===")
old_articles = db.query(Article).filter(
    Article.image_url != None,
    Article.image_url != '',
    Article.id < 84
).order_by(Article.timestamp.desc()).limit(3).all()

for a in old_articles:
    print(f"ID {a.id}: {a.image_url}")

print("\n=== New article (not working) ===")
new_article = db.query(Article).filter(Article.id == 84).first()
if new_article:
    print(f"ID {new_article.id}: {new_article.image_url}")

db.close()
