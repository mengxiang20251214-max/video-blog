from datetime import datetime

from sqlalchemy import Boolean, Column, DateTime, ForeignKey, Integer, String, Text

from backend.database import Base


class Video(Base):
    __tablename__ = "videos"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(200), nullable=False)
    description = Column(Text, default="")
    video_url = Column(String(500), nullable=False)
    cover_url = Column(String(500), default="")
    category = Column(String(50), default="未分类")
    tags = Column(String(200), default="")
    views = Column(Integer, default=0)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)


class Advertisement(Base):
    __tablename__ = "advertisements"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(200), nullable=False)
    image_url = Column(String(500), default="")
    link_url = Column(String(500), default="#")
    position = Column(String(20), default="right")  # top/left/right/bottom
    sort_order = Column(Integer, default=0)
    is_active = Column(Boolean, default=True)
    clicks = Column(Integer, default=0)
    created_at = Column(DateTime, default=datetime.utcnow)


class VideoViewLog(Base):
    """记录每次浏览，用于 7 天热门排行"""

    __tablename__ = "video_view_logs"

    id = Column(Integer, primary_key=True, index=True)
    video_id = Column(Integer, ForeignKey("videos.id"), nullable=False, index=True)
    viewed_at = Column(DateTime, default=datetime.utcnow, index=True)
