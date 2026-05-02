import requests
from datetime import datetime
from flask import Blueprint, request, jsonify, session
from flask_login import login_user, logout_user, login_required, current_user
from werkzeug.security import generate_password_hash, check_password_hash
from models import User
from extensions import db

auth = Blueprint('auth', __name__)

@auth.route('/register', methods=['POST'])
def register():
    data = request.get_json()
    
    if not data or not data.get('username') or not data.get('password'):
        return jsonify({'code': 400, 'msg': '请提供用户名和密码'}), 400
    
    if User.query.filter_by(username=data.get('username')).first():
        return jsonify({'code': 400, 'msg': '用户名已存在'}), 400
    
    user = User(
        username=data.get('username'),
        password_hash=generate_password_hash(data.get('password'))
    )
    db.session.add(user)
    db.session.commit()
    
    return jsonify({'code': 200, 'msg': '注册成功'})

@auth.route('/login', methods=['POST'])
def login():
    data = request.get_json()
    
    if not data or not data.get('username') or not data.get('password'):
        return jsonify({'code': 400, 'msg': '请提供用户名和密码'}), 400
    
    user = User.query.filter_by(username=data.get('username')).first()
    
    if not user or not check_password_hash(user.password_hash, data.get('password')):
        return jsonify({'code': 401, 'msg': '用户名或密码错误'}), 401
    
    login_user(user, remember=True)
    session.permanent = True
    
    server_time = datetime.now()
    
    return jsonify({
        'code': 200,
        'msg': '登录成功',
        'data': {
            'id': user.id,
            'username': user.username,
            'api_url': user.api_url,
            'server_time': server_time.isoformat(),
            'server_hour': server_time.hour
        }
    })

@auth.route('/logout', methods=['POST'])
@login_required
def logout():
    logout_user()
    return jsonify({'code': 200, 'msg': '退出成功'})

@auth.route('/user', methods=['GET'])
@login_required
def get_user():
    server_time = datetime.now()
    return jsonify({
        'code': 200,
        'data': {
            'id': current_user.id,
            'username': current_user.username,
            'api_url': current_user.api_url,
            'server_time': server_time.isoformat(),
            'server_hour': server_time.hour
        }
    })

def validate_api_url(api_url):
    if not api_url or not api_url.strip():
        return False, '请提供API地址'
    
    api_url = api_url.strip()
    
    try:
        response = requests.get(api_url, timeout=10)
        response.raise_for_status()
        data = response.json()
        
        if data.get('code') != 200:
            return False, f"API返回错误: {data.get('msg', '未知错误')}"
        
        songs = data.get('data', [])
        if not isinstance(songs, list):
            return False, 'API返回格式错误: data 应为数组'
        
        if len(songs) > 0:
            first_song = songs[0]
            required_fields = ['id', 'song', 'sing', 'url']
            for field in required_fields:
                if field not in first_song:
                    return False, f"API返回格式错误: 缺少必填字段 '{field}'"
        
        return True, 'API验证成功'
        
    except requests.exceptions.RequestException as e:
        return False, f"请求API失败: {str(e)}"
    except ValueError as e:
        return False, f"API返回非JSON格式: {str(e)}"
    except Exception as e:
        return False, f"验证API时发生错误: {str(e)}"

@auth.route('/api_url', methods=['PUT'])
@login_required
def update_api_url():
    data = request.get_json()
    
    if not data or 'api_url' not in data:
        return jsonify({'code': 400, 'msg': '请提供API地址'}), 400
    
    api_url = data.get('api_url', '').strip()
    
    if api_url:
        is_valid, message = validate_api_url(api_url)
        if not is_valid:
            return jsonify({'code': 400, 'msg': message}), 400
    
    current_user.api_url = api_url
    db.session.commit()
    
    return jsonify({'code': 200, 'msg': 'API地址更新成功'})

@auth.route('/test_api', methods=['POST'])
@login_required
def test_api():
    data = request.get_json()
    
    if not data or 'api_url' not in data:
        return jsonify({'code': 400, 'msg': '请提供API地址'}), 400
    
    api_url = data.get('api_url', '').strip()
    
    is_valid, message = validate_api_url(api_url)
    
    if is_valid:
        return jsonify({'code': 200, 'msg': message, 'success': True})
    else:
        return jsonify({'code': 400, 'msg': message, 'success': False})
