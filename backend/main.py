from datetime import datetime, timedelta
from pathlib import Path

from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from starlette.middleware.sessions import SessionMiddleware

from backend.admin import router as admin_router
from backend.database import init_db
from backend.models import Advertisement, Video, VideoViewLog
from backend.routes import router as page_router

BASE_DIR = Path(__file__).resolve().parent.parent

app = FastAPI(title="Video Blog", version="3.0")
app.add_middleware(SessionMiddleware, secret_key="video-blog-secret-key-change-me")
app.mount("/static", StaticFiles(directory=str(BASE_DIR / "static")), name="static")
app.mount("/videos", StaticFiles(directory=str(BASE_DIR / "videos")), name="videos")

app.include_router(page_router)
app.include_router(admin_router)


@app.on_event("startup")
def on_startup():
    init_db()
    _seed_sample_data()


def _seed_sample_data():
    from backend.database import SessionLocal

    db = SessionLocal()
    try:
        if db.query(Video).count() == 0:
            samples = [
                Video(
                    title="Python 入门教程",
                    description="零基础学习 Python 编程语言的基础语法与实战案例。",
                    video_url="https://www.youtube.com/embed/rfscVS0vtbw",
                    cover_url="https://picsum.photos/seed/python/1280/720",
                    category="教程",
                    tags="Python,编程,入门",
                    views=128,
                ),
                Video(
                    title="城市夜景 Vlog",
                    description="记录一次城市夜跑，分享沿途的风景与感受。",
                    video_url="https://interactive-examples.mdn.mozilla.net/media/cc0-videos/flower.mp4",
                    cover_url="https://picsum.photos/seed/city/1280/720",
                    category="生活",
                    tags="Vlog,夜景,城市",
                    views=56,
                ),
                Video(
                    title="独立游戏试玩",
                    description="本期试玩一款像素风独立游戏，体验复古玩法。",
                    video_url="https://www.youtube.com/embed/jNQXAC9IVRw",
                    cover_url="https://picsum.photos/seed/game/1280/720",
                    category="游戏",
                    tags="游戏,试玩,独立游戏",
                    views=203,
                ),
                Video(
                    title="4K 自然风光纪录片",
                    description="探索壮丽山河，感受大自然的鬼斧神工。",
                    video_url="https://interactive-examples.mdn.mozilla.net/media/cc0-videos/flower.mp4",
                    cover_url="https://picsum.photos/seed/nature/1280/720",
                    category="生活",
                    tags="纪录片,自然,4K",
                    views=412,
                ),
                Video(
                    title="Web 前端进阶指南",
                    description="深入理解现代前端框架与工程化实践。",
                    video_url="https://www.youtube.com/embed/rfscVS0vtbw",
                    cover_url="https://picsum.photos/seed/frontend/1280/720",
                    category="教程",
                    tags="前端,JavaScript,React",
                    views=89,
                ),
            ]
            db.add_all(samples)
            db.commit()

            for v in db.query(Video).all():
                for _ in range(min(v.views, 5)):
                    db.add(VideoViewLog(video_id=v.id, viewed_at=datetime.utcnow()))
            db.commit()

        if db.query(Advertisement).count() == 0:
            ads = [
                Advertisement(
                    title="限时优惠 · 会员年费 5 折",
                    image_url="https://picsum.photos/seed/vip-top/1200/200",
                    link_url="https://example.com/vip",
                    position="top",
                    sort_order=1,
                    is_active=True,
                ),
                Advertisement(
                    title="热门独立游戏 · 限时免费",
                    image_url="https://picsum.photos/seed/game-ad/300/400",
                    link_url="https://example.com/game",
                    position="left",
                    sort_order=1,
                    is_active=True,
                ),
                Advertisement(
                    title="VIP 尊享套餐 · 4K 无广告",
                    image_url="https://picsum.photos/seed/vip-right/300/180",
                    link_url="https://example.com/vip-pro",
                    position="right",
                    sort_order=1,
                    is_active=True,
                ),
                Advertisement(
                    title="新用户首月仅需 9.9 元",
                    image_url="https://picsum.photos/seed/promo/300/180",
                    link_url="https://example.com/new-user",
                    position="right",
                    sort_order=2,
                    is_active=True,
                ),
            ]
            db.add_all(ads)
            db.commit()

        if db.query(VideoViewLog).count() == 0:
            for v in db.query(Video).all():
                count = min(max(v.views, 1), 8)
                for i in range(count):
                    db.add(
                        VideoViewLog(
                            video_id=v.id,
                            viewed_at=datetime.utcnow() - timedelta(days=i % 6),
                        )
                    )
            db.commit()
    finally:
        db.close()
