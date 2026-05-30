#!/usr/bin/env python3
"""视频博客启动脚本"""

import sys
from pathlib import Path

import uvicorn

ROOT_DIR = Path(__file__).resolve().parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

if __name__ == "__main__":
    print("=" * 50)
    print("  Video Blog starting...")
    print("  URL: http://localhost:8000")
    print("  Admin: http://localhost:8000/admin")
    print("  Password: admin123")
    print("=" * 50)
    uvicorn.run(
        "backend.main:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
    )
