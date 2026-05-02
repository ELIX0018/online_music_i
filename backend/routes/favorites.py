from flask import Blueprint, request, jsonify
from flask_login import login_required, current_user
from models import Favorite
from extensions import db

favorites = Blueprint('favorites', __name__)

@favorites.route('/favorites', methods=['GET'])
@login_required
def get_favorites():
    favorites = Favorite.query.filter_by(user_id=current_user.id).order_by(Favorite.created_at.desc()).all()
    
    formatted_favorites = []
    for fav in favorites:
        formatted_favorites.append({
            'id': fav.id,
            'song_id': fav.song_id,
            'song': fav.song_name,
            'alias': fav.song_alias,
            'sing': fav.song_sing,
            'pic': fav.song_pic,
            'url': fav.song_url
        })
    
    return jsonify({
        'code': 200,
        'msg': 'success',
        'data': formatted_favorites
    })

@favorites.route('/favorites', methods=['POST'])
@login_required
def add_favorite():
    data = request.get_json()
    
    if not data:
        return jsonify({'code': 400, 'msg': '请提供收藏信息'}), 400
    
    existing = Favorite.query.filter_by(
        user_id=current_user.id,
        song_id=data.get('id')
    ).first()
    
    if existing:
        return jsonify({'code': 400, 'msg': '该歌曲已在收藏夹中'}), 400
    
    favorite = Favorite(
        user_id=current_user.id,
        song_id=data.get('id'),
        song_name=data.get('song', '未知歌曲'),
        song_alias=data.get('alias', '未知专辑'),
        song_sing=data.get('sing', '未知歌手'),
        song_pic=data.get('pic', ''),
        song_url=data.get('url', '')
    )
    
    db.session.add(favorite)
    db.session.commit()
    
    return jsonify({'code': 200, 'msg': '收藏成功'})

@favorites.route('/favorites/<int:song_id>', methods=['DELETE'])
@login_required
def remove_favorite(song_id):
    favorite = Favorite.query.filter_by(
        user_id=current_user.id,
        song_id=song_id
    ).first()
    
    if not favorite:
        return jsonify({'code': 404, 'msg': '未找到该收藏'}), 404
    
    db.session.delete(favorite)
    db.session.commit()
    
    return jsonify({'code': 200, 'msg': '取消收藏成功'})

@favorites.route('/favorites/check/<int:song_id>', methods=['GET'])
@login_required
def check_favorite(song_id):
    favorite = Favorite.query.filter_by(
        user_id=current_user.id,
        song_id=song_id
    ).first()
    
    return jsonify({
        'code': 200,
        'data': {
            'is_favorite': favorite is not None
        }
    })
