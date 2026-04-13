from database import SessionLocal, Article

db = SessionLocal()

# Revert: Change /api/images/ back to /article-images/
articles = db.query(Article).filter(Article.image_url.like('/api/images/%')).all()

print(f"Found {len(articles)} articles to revert")

for article in articles:
    old_url = article.image_url
    new_url = old_url.replace('/api/images/', '/article-images/')
    article.image_url = new_url
    print(f"  Article {article.id}: {old_url} -> {new_url}")

db.commit()
print("Done! URLs reverted to /article-images/")
db.close()
