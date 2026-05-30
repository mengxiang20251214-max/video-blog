from datetime import datetime, timedelta
from math import ceil
from typing import Optional

from fastapi import APIRouter, Depends, Query, Request
from fastapi.responses import HTMLResponse, JSONResponse
from fastapi.templating import Jinja2Templates
from sqlalchemy import case, desc, func, or_
from sqlalchemy.orm import Session

from backend.database import get_db
from backend.models import Advertisement, Video, VideoViewLog

router = APIRouter()
templates = Jinja2Templates(directory="backend/templates")

PAGE_SIZE = 12


def get_categories(db: Session) -> list[str]:
    rows = (
        db.query(Video.category)
        .filter(Video.category.isnot(None), Video.category != "")
        .distinct()
        .order_by(Video.category)
        .all()
    )
    return [row[0] for row in rows]


def get_ads(db: Session, position: str) -> list[Advertisement]:
    return (
        db.query(Advertisement)
        .filter(Advertisement.position == position, Advertisement.is_active.is_(True))
        .order_by(Advertisement.sort_order, Advertisement.id)
        .all()
    )


def get_hot_videos(db: Session, limit: int = 10) -> list[Video]:
    since = datetime.utcnow() - timedelta(days=7)
    hot_ids = (
        db.query(
            VideoViewLog.video_id,
            func.count(VideoViewLog.id).label("cnt"),
        )
        .filter(VideoViewLog.viewed_at >= since)
        .group_by(VideoViewLog.video_id)
        .order_by(desc("cnt"))
        .limit(limit)
        .all()
    )
    if hot_ids:
        id_order = [row[0] for row in hot_ids]
        videos = db.query(Video).filter(Video.id.in_(id_order)).all()
        video_map = {v.id: v for v in videos}
        return [video_map[i] for i in id_order if i in video_map]
    return db.query(Video).order_by(desc(Video.views)).limit(limit).all()


def get_featured_videos(db: Session, limit: int = 5) -> list[Video]:
    return db.query(Video).order_by(desc(Video.views)).limit(limit).all()


def get_common_context(db: Session) -> dict:
    return {
        "categories": get_categories(db),
        "ads_top": get_ads(db, "top"),
        "ads_left": get_ads(db, "left"),
        "ads_right": get_ads(db, "right"),
        "ads_bottom": get_ads(db, "bottom"),
        "hot_videos": get_hot_videos(db, 10),
    }


def build_pagination(page: int, total: int, page_size: int = PAGE_SIZE) -> dict:
    total_pages = max(1, ceil(total / page_size)) if total > 0 else 1
    page = max(1, min(page, total_pages))
    return {
        "page": page,
        "total_pages": total_pages,
        "total": total,
        "page_size": page_size,
        "has_prev": page > 1,
        "has_next": page < total_pages,
        "prev_page": page - 1,
        "next_page": page + 1,
    }


def video_to_dict(video: Video) -> dict:
    return {
        "id": video.id,
        "title": video.title,
        "description": video.description or "",
        "cover_url": video.cover_url or "",
        "category": video.category,
        "tags": video.tags or "",
        "views": video.views,
        "created_at": video.created_at.strftime("%Y-%m-%d %H:%M"),
    }


def ad_to_dict(ad: Advertisement) -> dict:
    return {
        "id": ad.id,
        "title": ad.title,
        "image_url": ad.image_url,
        "link_url": ad.link_url,
        "position": ad.position,
        "sort_order": ad.sort_order,
        "clicks": ad.clicks,
    }


def query_videos_list(db: Session, page: int) -> tuple[list[Video], dict]:
    total = db.query(func.count(Video.id)).scalar() or 0
    pagination = build_pagination(page, total)
    videos = (
        db.query(Video)
        .order_by(desc(Video.created_at))
        .offset((pagination["page"] - 1) * PAGE_SIZE)
        .limit(PAGE_SIZE)
        .all()
    )
    return videos, pagination


def query_search_videos(db: Session, keyword: str, page: int) -> tuple[list[Video], dict]:
    pattern = f"%{keyword}%"
    relevance = case(
        (Video.title.like(pattern), 2),
        (Video.description.like(pattern), 1),
        else_=0,
    )
    base_query = db.query(Video).filter(
        or_(Video.title.like(pattern), Video.description.like(pattern))
    )
    total = base_query.count()
    pagination = build_pagination(page, total)
    videos = (
        base_query.order_by(desc(relevance), desc(Video.created_at))
        .offset((pagination["page"] - 1) * PAGE_SIZE)
        .limit(PAGE_SIZE)
        .all()
    )
    return videos, pagination


def query_category_videos(
    db: Session, category_name: str, page: int
) -> tuple[list[Video], dict]:
    base_query = db.query(Video).filter(Video.category == category_name)
    total = base_query.count()
    pagination = build_pagination(page, total)
    videos = (
        base_query.order_by(desc(Video.created_at))
        .offset((pagination["page"] - 1) * PAGE_SIZE)
        .limit(PAGE_SIZE)
        .all()
    )
    return videos, pagination


def log_video_view(db: Session, video_id: int):
    db.add(VideoViewLog(video_id=video_id))
    video = db.query(Video).filter(Video.id == video_id).first()
    if video:
        video.views += 1
    db.commit()
    if video:
        db.refresh(video)
    return video


@router.get("/", response_class=HTMLResponse)
def index(
    request: Request,
    page: int = Query(1, ge=1),
    db: Session = Depends(get_db),
):
    videos, pagination = query_videos_list(db, page)
    ctx = get_common_context(db)
    ctx.update(
        {
            "request": request,
            "videos": videos,
            "pagination": pagination,
            "featured_videos": get_featured_videos(db, 5),
        }
    )
    return templates.TemplateResponse("index.html", ctx)


@router.get("/about", response_class=HTMLResponse)
def about_page(request: Request, db: Session = Depends(get_db)):
    ctx = get_common_context(db)
    ctx["request"] = request
    return templates.TemplateResponse("about.html", ctx)


@router.get("/video/{video_id}", response_class=HTMLResponse)
def video_detail(
    video_id: int,
    request: Request,
    db: Session = Depends(get_db),
):
    video = db.query(Video).filter(Video.id == video_id).first()
    ctx = get_common_context(db)
    if not video:
        ctx.update({"request": request, "video": None, "related_videos": []})
        return templates.TemplateResponse("video.html", ctx, status_code=404)

    related_videos = (
        db.query(Video)
        .filter(Video.category == video.category, Video.id != video.id)
        .order_by(desc(Video.created_at))
        .limit(6)
        .all()
    )
    ctx.update(
        {
            "request": request,
            "video": video,
            "related_videos": related_videos,
        }
    )
    return templates.TemplateResponse("video.html", ctx)


@router.get("/search", response_class=HTMLResponse)
def search(
    request: Request,
    q: Optional[str] = Query(None),
    page: int = Query(1, ge=1),
    db: Session = Depends(get_db),
):
    keyword = (q or "").strip()
    ctx = get_common_context(db)
    ctx["request"] = request
    ctx["keyword"] = keyword

    if not keyword:
        ctx.update({"videos": [], "pagination": build_pagination(1, 0)})
        return templates.TemplateResponse("search.html", ctx)

    videos, pagination = query_search_videos(db, keyword, page)
    ctx.update({"videos": videos, "pagination": pagination})
    return templates.TemplateResponse("search.html", ctx)


@router.get("/category/{category_name}", response_class=HTMLResponse)
def category_page(
    category_name: str,
    request: Request,
    page: int = Query(1, ge=1),
    db: Session = Depends(get_db),
):
    videos, pagination = query_category_videos(db, category_name, page)
    ctx = get_common_context(db)
    ctx.update(
        {
            "request": request,
            "videos": videos,
            "category_name": category_name,
            "pagination": pagination,
        }
    )
    return templates.TemplateResponse("category.html", ctx)


# ========== JSON API ==========


@router.get("/api/videos")
def api_videos(page: int = Query(1, ge=1), db: Session = Depends(get_db)):
    videos, pagination = query_videos_list(db, page)
    return {
        "videos": [video_to_dict(v) for v in videos],
        "pagination": pagination,
    }


@router.get("/api/search")
def api_search(
    q: str = Query(""),
    page: int = Query(1, ge=1),
    db: Session = Depends(get_db),
):
    keyword = q.strip()
    if not keyword:
        return {"videos": [], "pagination": build_pagination(1, 0)}
    videos, pagination = query_search_videos(db, keyword, page)
    return {
        "videos": [video_to_dict(v) for v in videos],
        "pagination": pagination,
        "keyword": keyword,
    }


@router.get("/api/category/{category_name}")
def api_category(
    category_name: str,
    page: int = Query(1, ge=1),
    db: Session = Depends(get_db),
):
    videos, pagination = query_category_videos(db, category_name, page)
    return {
        "videos": [video_to_dict(v) for v in videos],
        "pagination": pagination,
        "category": category_name,
    }


@router.get("/api/video/{video_id}/related")
def api_related_videos(video_id: int, db: Session = Depends(get_db)):
    video = db.query(Video).filter(Video.id == video_id).first()
    if not video:
        return JSONResponse({"error": "Video not found"}, status_code=404)
    related = (
        db.query(Video)
        .filter(Video.category == video.category, Video.id != video.id)
        .order_by(desc(Video.created_at))
        .limit(6)
        .all()
    )
    return {"videos": [video_to_dict(v) for v in related]}


@router.post("/api/video/{video_id}/view")
def api_increment_view(video_id: int, db: Session = Depends(get_db)):
    video = db.query(Video).filter(Video.id == video_id).first()
    if not video:
        return JSONResponse({"error": "Video not found"}, status_code=404)
    video = log_video_view(db, video_id)
    return {"id": video.id, "views": video.views}


@router.get("/api/ads")
def api_ads(position: str = Query("right"), db: Session = Depends(get_db)):
    ads = get_ads(db, position)
    return {"ads": [ad_to_dict(a) for a in ads]}


@router.post("/api/ads/{ad_id}/click")
def api_ad_click(ad_id: int, db: Session = Depends(get_db)):
    ad = db.query(Advertisement).filter(Advertisement.id == ad_id).first()
    if not ad:
        return JSONResponse({"error": "Ad not found"}, status_code=404)
    ad.clicks += 1
    db.commit()
    return {"id": ad.id, "clicks": ad.clicks}


@router.get("/api/hot-videos")
def api_hot_videos(limit: int = Query(10, ge=1, le=20), db: Session = Depends(get_db)):
    videos = get_hot_videos(db, limit)
    return {"videos": [video_to_dict(v) for v in videos]}
