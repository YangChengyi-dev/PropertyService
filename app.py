from flask import Flask, jsonify, request, render_template, g
from flask_sqlalchemy import SQLAlchemy
from flask_migrate import Migrate
from flask_cors import CORS
from flask_jwt_extended import JWTManager
from datetime import datetime
import os
from config import config

app = Flask(__name__)

# 加载配置
config_name = os.environ.get('FLASK_CONFIG', 'development')
app.config.from_object(config[config_name])

from models import db
db.init_app(app)
migrate = Migrate(app, db)
jwt = JWTManager(app)
CORS(app)

from models import *

# 注册蓝图
from routes.auth import auth_bp
from routes.owner_new import owner_bp
from routes.repair import repair_bp
from routes.fee import fee_bp
from routes.complaint import complaint_bp
from routes.announcement import announcement_bp
from routes.visitor import visitor_bp
from routes.analytics import analytics_bp

app.register_blueprint(auth_bp, url_prefix='/api/auth')
app.register_blueprint(owner_bp, url_prefix='/api/owner')
app.register_blueprint(repair_bp, url_prefix='/api/repair')
app.register_blueprint(fee_bp, url_prefix='/api/fee')
app.register_blueprint(complaint_bp, url_prefix='/api/complaint')
app.register_blueprint(announcement_bp, url_prefix='/api/announcement')
app.register_blueprint(visitor_bp, url_prefix='/api/visitor')
app.register_blueprint(analytics_bp, url_prefix='/api/analytics')

@app.before_request
def _start_timer():
    g.__start_time = datetime.now()

@app.after_request
def _add_timing_header(response):
    try:
        if hasattr(g, '__start_time'):
            delta = (datetime.now() - g.__start_time).total_seconds() * 1000
            response.headers['X-Response-Time-ms'] = f"{delta:.1f}"
    except Exception:
        pass
    return response

# 根路由
@app.route('/')
def index():
    return render_template('index.html')

# 健康检查
@app.route('/health')
def health_check():
    return jsonify({
        'status': 'healthy',
        'timestamp': datetime.now().isoformat(),
        'database': 'connected'
    })

# 错误处理
@app.errorhandler(404)
def not_found(error):
    return jsonify({'error': 'Not found'}), 404

@app.errorhandler(500)
def internal_error(error):
    db.session.rollback()
    return jsonify({'error': 'Internal server error'}), 500

if __name__ == '__main__':
    with app.app_context():
        db.create_all()
    port = int(os.environ.get('PORT', '8088'))
    app.run(debug=True, host='0.0.0.0', port=port)
