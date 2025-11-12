#!/usr/bin/env python
# 根目录下的 api/index.py 用于 Vercel Serverless 入口
import sys
import os
# 把项目根目录加入路径，确保可以 import app
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from app import app as app

# Vercel 需要暴露一个名为 app 的 WSGI 对象
# 这里直接返回 Flask 实例即可
# 注意：Vercel 会在 build 阶段安装 requirements.txt 中的依赖
# 请确保 requirements.txt 中的版本兼容 python3.12