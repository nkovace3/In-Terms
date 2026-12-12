from sqlalchemy.orm import Session
from sqlalchemy import select, text
from datetime import datetime, timedelta

from models import Article, InTerms
from schemas.rss import RSSResult
from schemas.outputs import FinalStory, StoryDynamics, InTermsResult

async def save_article(
    db: Session,
    article: RSSResult,
    story: FinalStory,
    dynamics: StoryDynamics,
    embedding: list[float],
    content_embedding: list[float] | None = None,
) -> Article:
    db_article = Article(
        title=article.title,
        url=article.url,
        published_at=article.published_at,
        source=article.source,
        headline=story.headline,
        summary=story.summary,
        key_points=story.key_points,
        category=article.category,
        dynamics=dynamics.model_dump(),
        embedding=embedding,
        content_embedding=content_embedding,
        # getattr: the editor's output is model_construct'ed (unvalidated),
        # so a missing field must land as None (blocked), not crash.
        sensitive=getattr(story, "sensitive", None),
    )

    db.add(db_article)
    db.commit()
    db.refresh(db_article)

    return db_article

async def get_all_articles(db: Session) -> list[Article]:
    statement = (
        select(Article)
        .from_statement(text("SELECT * FROM articles ORDER BY published_at DESC"))
    )

    return list(db.scalars(statement).all())

async def get_article(db: Session, article_id: int) -> Article | None:
    statement = (
            select(Article)
            .from_statement(text("SELECT * FROM articles WHERE id = :article_id"))
            .params(article_id=article_id)
        )
    return db.scalars(statement).first()

async def article_exists(db: Session, check_url: str) -> bool:
    statement = (
        select(Article)
        .from_statement(text("SELECT id FROM articles WHERE url = :check_url"))
        .params(check_url=check_url)
    )   
    return db.scalar(statement) is not None

async def find_similar_articles(
    db: Session,
    category: str,
    embedding: list[float],
    limit: int = 5,
    days_back: int = 14,
    exclude_sensitive: bool = False,
) -> list[Article]:
    time_cutoff = datetime.utcnow() - timedelta(days=days_back)
    # exclude_sensitive: In Terms compares against these, and a trade story
    # shouldn't be likened to a shooting. IS FALSE also drops unclassified rows.
    sensitive_filter = "AND sensitive IS FALSE " if exclude_sensitive else ""
    statement = (
        select(Article)
        .from_statement(text(f"SELECT * FROM articles WHERE embedding IS NOT NULL AND category = :category AND published_at >= :time_cutoff {sensitive_filter}ORDER BY embedding <=> CAST(:embedding AS vector) LIMIT :limit"))
        .params(embedding=embedding, category=category, time_cutoff=time_cutoff, limit=limit)
        )

    return list(db.scalars(statement).all())

async def find_duplicate_article(
    db: Session,
    category: str,
    content_embedding: list[float],
    max_distance: float,
    days_back: int = 3,
) -> Article | None:
    """The closest recent article in this category that tells the same story, if any."""
    time_cutoff = datetime.utcnow() - timedelta(days=days_back)
    statement = (
        select(Article)
        .from_statement(text(
            "SELECT * FROM articles WHERE content_embedding IS NOT NULL AND category = :category "
            "AND published_at >= :time_cutoff "
            "AND (content_embedding <=> CAST(:embedding AS vector)) <= :max_distance "
            "ORDER BY content_embedding <=> CAST(:embedding AS vector) LIMIT 1"
        ))
        .params(embedding=content_embedding, category=category, time_cutoff=time_cutoff, max_distance=max_distance)
    )

    return db.scalars(statement).first()

async def get_in_terms(db: Session, article_id: int, target_category: str) -> InTerms | None:
    statement = (
        select(InTerms)
        .from_statement(text("SELECT * FROM in_terms WHERE article_id = :article_id AND target_category = :target_category"))
        .params(article_id=article_id, target_category=target_category)
    )

    return db.scalars(statement).first()

async def count_in_terms_since(db: Session, since: datetime) -> int:
    statement = (
        text("SELECT COUNT(*) FROM in_terms WHERE created_at >= :since")
        .bindparams(since=since)
    )
    return db.scalar(statement)

async def save_in_terms(
    db: Session,
    article_id: int,
    target_category: str,
    result: InTermsResult,
    reference_article_id: int | None = None,
) -> InTerms:
    db_in_terms = InTerms(
        article_id=article_id,
        target_category=target_category,
        headline=result.headline,
        summary=result.summary,
        key_points=result.key_points,
        reference_article_id=reference_article_id,
    )

    db.add(db_in_terms)
    db.commit()
    db.refresh(db_in_terms)

    return db_in_terms