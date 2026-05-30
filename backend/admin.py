from datetime import datetime
from typing import Optional

from fastapi import APIRouter, Depends, Form, Request
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session

from backend.database import get_db
from backend.models import Advertisement, Video
from backend.routes import get_categories, get_common_context

router = APIRouter(prefix="/admin", tags=["admin"])
templates = Jinja2Templates(directory="backend/templates")

ADMIN_PASSWORD = "admin123"
SESSION_KEY = "admin_authenticated"


def is_authenticated(request: Request) -> bool:
    return request.session.get(SESSION_KEY) is True


def admin_context(request: Request, db: Session, **extra) -> dict:
    ctx = get_common_context(db)
    ctx.update(
        {
            "request": request,
            "authenticated": is_authenticated(request),
            "message": request.query_params.get("message"),
            "error": request.query_params.get("error"),
        }
    )
    ctx.update(extra)
    return ctx


@router.get("", response_class=HTMLResponse)
def admin_page(request: Request, db: Session = Depends(get_db)):
    recent_videos = db.query(Video).order_by(Video.created_at.desc()).limit(10).all()
    return templates.TemplateResponse(
        "admin.html",
        admin_context(request, db, recent_videos=recent_videos, edit_video=None),
    )


@router.get("/ads", response_class=HTMLResponse)
def admin_ads_page(request: Request, db: Session = Depends(get_db)):
    ads = db.query(Advertisement).order_by(Advertisement.position, Advertisement.sort_order).all()
    return templates.TemplateResponse(
        "admin_ads.html",
        admin_context(request, db, ads=ads, edit_ad=None),
    )


@router.post("/login")
def admin_login(request: Request, password: str = Form(...)):
    if password == ADMIN_PASSWORD:
        request.session[SESSION_KEY] = True
        return RedirectResponse(url="/admin", status_code=303)
    return RedirectResponse(url="/admin?error=密码错误", status_code=303)


@router.post("/logout")
def admin_logout(request: Request):
    request.session.clear()
    return RedirectResponse(url="/admin", status_code=303)


@router.post("/videos")
def create_video(
    request: Request,
    title: str = Form(...),
    description: str = Form(""),
    video_url: str = Form(...),
    cover_url: str = Form(""),
    category: str = Form("未分类"),
    tags: str = Form(""),
    db: Session = Depends(get_db),
):
    if not is_authenticated(request):
        return RedirectResponse(url="/admin?error=请先登录", status_code=303)

    video = Video(
        title=title.strip(),
        description=description.strip(),
        video_url=video_url.strip(),
        cover_url=cover_url.strip(),
        category=category.strip() or "未分类",
        tags=tags.strip(),
    )
    db.add(video)
    db.commit()
    return RedirectResponse(url="/admin?message=视频添加成功", status_code=303)


@router.get("/edit/{video_id}", response_class=HTMLResponse)
def edit_video_page(video_id: int, request: Request, db: Session = Depends(get_db)):
    if not is_authenticated(request):
        return RedirectResponse(url="/admin?error=请先登录", status_code=303)

    video = db.query(Video).filter(Video.id == video_id).first()
    if not video:
        return RedirectResponse(url="/admin?error=视频不存在", status_code=303)

    recent_videos = db.query(Video).order_by(Video.created_at.desc()).limit(10).all()
    return templates.TemplateResponse(
        "admin.html",
        admin_context(request, db, recent_videos=recent_videos, edit_video=video),
    )


@router.post("/edit/{video_id}")
def update_video(
    video_id: int,
    request: Request,
    title: str = Form(...),
    description: str = Form(""),
    video_url: str = Form(...),
    cover_url: str = Form(""),
    category: str = Form("未分类"),
    tags: str = Form(""),
    db: Session = Depends(get_db),
):
    if not is_authenticated(request):
        return RedirectResponse(url="/admin?error=请先登录", status_code=303)

    video = db.query(Video).filter(Video.id == video_id).first()
    if not video:
        return RedirectResponse(url="/admin?error=视频不存在", status_code=303)

    video.title = title.strip()
    video.description = description.strip()
    video.video_url = video_url.strip()
    video.cover_url = cover_url.strip()
    video.category = category.strip() or "未分类"
    video.tags = tags.strip()
    video.updated_at = datetime.utcnow()
    db.commit()
    return RedirectResponse(url="/admin?message=视频更新成功", status_code=303)


@router.post("/delete/{video_id}")
def delete_video(video_id: int, request: Request, db: Session = Depends(get_db)):
    if not is_authenticated(request):
        return RedirectResponse(url="/admin?error=请先登录", status_code=303)

    video = db.query(Video).filter(Video.id == video_id).first()
    if video:
        db.delete(video)
        db.commit()
        return RedirectResponse(url="/admin?message=视频已删除", status_code=303)
    return RedirectResponse(url="/admin?error=视频不存在", status_code=303)


@router.post("/ads")
def create_ad(
    request: Request,
    title: str = Form(...),
    image_url: str = Form(""),
    link_url: str = Form("#"),
    position: str = Form("right"),
    sort_order: int = Form(0),
    is_active: Optional[str] = Form(None),
    db: Session = Depends(get_db),
):
    if not is_authenticated(request):
        return RedirectResponse(url="/admin/ads?error=请先登录", status_code=303)

    ad = Advertisement(
        title=title.strip(),
        image_url=image_url.strip(),
        link_url=link_url.strip() or "#",
        position=position.strip(),
        sort_order=sort_order,
        is_active=is_active == "true",
    )
    db.add(ad)
    db.commit()
    return RedirectResponse(url="/admin/ads?message=广告添加成功", status_code=303)


@router.get("/ads/edit/{ad_id}", response_class=HTMLResponse)
def edit_ad_page(ad_id: int, request: Request, db: Session = Depends(get_db)):
    if not is_authenticated(request):
        return RedirectResponse(url="/admin/ads?error=请先登录", status_code=303)

    ad = db.query(Advertisement).filter(Advertisement.id == ad_id).first()
    if not ad:
        return RedirectResponse(url="/admin/ads?error=广告不存在", status_code=303)

    ads = db.query(Advertisement).order_by(Advertisement.position, Advertisement.sort_order).all()
    return templates.TemplateResponse(
        "admin_ads.html",
        admin_context(request, db, ads=ads, edit_ad=ad),
    )


@router.post("/ads/edit/{ad_id}")
def update_ad(
    ad_id: int,
    request: Request,
    title: str = Form(...),
    image_url: str = Form(""),
    link_url: str = Form("#"),
    position: str = Form("right"),
    sort_order: int = Form(0),
    is_active: Optional[str] = Form(None),
    db: Session = Depends(get_db),
):
    if not is_authenticated(request):
        return RedirectResponse(url="/admin/ads?error=请先登录", status_code=303)

    ad = db.query(Advertisement).filter(Advertisement.id == ad_id).first()
    if not ad:
        return RedirectResponse(url="/admin/ads?error=广告不存在", status_code=303)

    ad.title = title.strip()
    ad.image_url = image_url.strip()
    ad.link_url = link_url.strip() or "#"
    ad.position = position.strip()
    ad.sort_order = sort_order
    ad.is_active = is_active == "true"
    db.commit()
    return RedirectResponse(url="/admin/ads?message=广告更新成功", status_code=303)


@router.post("/ads/delete/{ad_id}")
def delete_ad(ad_id: int, request: Request, db: Session = Depends(get_db)):
    if not is_authenticated(request):
        return RedirectResponse(url="/admin/ads?error=请先登录", status_code=303)

    ad = db.query(Advertisement).filter(Advertisement.id == ad_id).first()
    if ad:
        db.delete(ad)
        db.commit()
        return RedirectResponse(url="/admin/ads?message=广告已删除", status_code=303)
    return RedirectResponse(url="/admin/ads?error=广告不存在", status_code=303)
