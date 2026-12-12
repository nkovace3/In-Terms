"""
Fill `content_embedding` for articles saved before the column existed.

Only touches rows where it IS NULL, so it's safe to re-run. One embedding
call per article. Dry run by default: it embeds everything, then lists the
pairs the duplicate check would have flagged, without saving.

    uv run python -m scripts.backfill_content_embeddings           # dry run
    uv run python -m scripts.backfill_content_embeddings --apply   # write results
"""

import argparse
import asyncio

from sqlalchemy import select, text

from config import get_settings
from database import SessionLocal
from models import Article
from services.dynamics import story_embedding_text
from services.google import create_embedding


async def backfill(apply: bool) -> None:
    db = SessionLocal()
    max_distance = get_settings().duplicate_max_distance
    try:
        articles = db.scalars(
            select(Article).where(Article.content_embedding.is_(None)).order_by(Article.id)
        ).all()

        semaphore = asyncio.Semaphore(8)

        async def embed(article: Article) -> list[float]:
            async with semaphore:
                response = await create_embedding(
                    story_embedding_text(article.headline, article.summary), label="embed_story",
                )
                return response.embeddings[0].values

        for article, vector in zip(articles, await asyncio.gather(*(embed(a) for a in articles))):
            article.content_embedding = vector
        db.flush()
        print(f"Embedded {len(articles)} articles.\n")

        # Same rule as find_duplicate_article: same category, within 3 days.
        pairs = db.execute(text(
            "SELECT a.id, b.id, a.content_embedding <=> b.content_embedding AS d, a.title, b.title "
            "FROM articles a JOIN articles b ON a.id < b.id AND a.category = b.category "
            "AND abs(extract(epoch FROM a.published_at - b.published_at)) <= 3 * 86400 "
            "WHERE a.content_embedding IS NOT NULL AND b.content_embedding IS NOT NULL "
            "AND (a.content_embedding <=> b.content_embedding) <= :max_distance ORDER BY d"
        ), {"max_distance": max_distance}).all()

        print(f"Pairs the duplicate check would flag (distance <= {max_distance}):")
        for a_id, b_id, distance, a_title, b_title in pairs:
            print(f"  {distance:.4f}  {a_id:>4} {a_title[:60]!r}\n          {b_id:>4} {b_title[:60]!r}")

        if apply:
            db.commit()
            print("\nSaved.")
        else:
            db.rollback()
            print("\nDry run, nothing saved. Re-run with --apply to write.")
    finally:
        db.close()


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[1])
    parser.add_argument("--apply", action="store_true", help="write results (default: dry run)")
    asyncio.run(backfill(parser.parse_args().apply))


if __name__ == "__main__":
    main()
