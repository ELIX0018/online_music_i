from datetime import datetime
from flask import Blueprint, request, jsonify
from flask_login import login_required, current_user
from models import PlayHistory, PlayCount
from extensions import db

history = Blueprint('history', __name__)

@history.route('/play', methods=['POST'])
@login_required
def record_play():
    data = request.get_json()
    
    if not data or not data.get('id'):
        return jsonify({'code': 400, 'msg': '请提供歌曲信息'}), 400
    
    song_id = data.get('id')
    song_name = data.get('song', '未知歌曲')
    song_alias = data.get('alias', '')
    song_sing = data.get('sing', '')
    song_pic = data.get('pic', '')
    song_url = data.get('url', '')
    
    try:
        play_history = PlayHistory(
            user_id=current_user.id,
            song_id=song_id,
            song_name=song_name,
            song_alias=song_alias,
            song_sing=song_sing,
            song_pic=song_pic,
            song_url=song_url
        )
        db.session.add(play_history)
        
        play_count = PlayCount.query.filter_by(
            user_id=current_user.id,
            song_id=song_id
        ).first()
        
        if play_count:
            play_count.play_count += 1
            play_count.last_played_at = datetime.utcnow()
            play_count.song_name = song_name
            play_count.song_alias = song_alias
            play_count.song_sing = song_sing
            play_count.song_pic = song_pic
            play_count.song_url = song_url
        else:
            play_count = PlayCount(
                user_id=current_user.id,
                song_id=song_id,
                song_name=song_name,
                song_alias=song_alias,
                song_sing=song_sing,
                song_pic=song_pic,
                song_url=song_url
            )
            db.session.add(play_count)
        
        db.session.commit()
        
        return jsonify({
            'code': 200,
            'msg': '播放记录已更新'
        })
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'code': 500, 'msg': f'记录播放失败: {str(e)}'}), 500

@history.route('/history', methods=['GET'])
@login_required
def get_history():
    try:
        page = request.args.get('page', 1, type=int)
        per_page = request.args.get('per_page', 50, type=int)
        
        pagination = PlayHistory.query.filter_by(
            user_id=current_user.id
        ).order_by(PlayHistory.played_at.desc()).paginate(
            page=page, per_page=per_page, error_out=False
        )
        
        formatted_history = []
        seen_song_ids = set()
        
        for item in pagination.items:
            if item.song_id not in seen_song_ids:
                seen_song_ids.add(item.song_id)
                formatted_history.append({
                    'id': item.id,
                    'song_id': item.song_id,
                    'song': item.song_name,
                    'alias': item.song_alias,
                    'sing': item.song_sing,
                    'pic': item.song_pic,
                    'url': item.song_url,
                    'played_at': item.played_at.isoformat() if item.played_at else None
                })
        
        return jsonify({
            'code': 200,
            'msg': 'success',
            'data': formatted_history,
            'total': pagination.total,
            'page': page,
            'per_page': per_page
        })
        
    except Exception as e:
        return jsonify({'code': 500, 'msg': f'获取历史失败: {str(e)}'}), 500

@history.route('/ranking', methods=['GET'])
@login_required
def get_ranking():
    try:
        limit = request.args.get('limit', 100, type=int)
        
        play_counts = PlayCount.query.filter_by(
            user_id=current_user.id
        ).order_by(PlayCount.play_count.desc(), PlayCount.last_played_at.desc()).limit(limit).all()
        
        formatted_ranking = []
        for item in play_counts:
            formatted_ranking.append({
                'id': item.id,
                'song_id': item.song_id,
                'song': item.song_name,
                'alias': item.song_alias,
                'sing': item.song_sing,
                'pic': item.song_pic,
                'url': item.song_url,
                'play_count': item.play_count,
                'last_played_at': item.last_played_at.isoformat() if item.last_played_at else None
            })
        
        return jsonify({
            'code': 200,
            'msg': 'success',
            'data': formatted_ranking
        })
        
    except Exception as e:
        return jsonify({'code': 500, 'msg': f'获取排行失败: {str(e)}'}), 500

@history.route('/history/<int:song_id>', methods=['DELETE'])
@login_required
def remove_history(song_id):
    try:
        PlayHistory.query.filter_by(
            user_id=current_user.id,
            song_id=song_id
        ).delete()
        
        PlayCount.query.filter_by(
            user_id=current_user.id,
            song_id=song_id
        ).delete()
        
        db.session.commit()
        
        return jsonify({
            'code': 200,
            'msg': '已移除该歌曲的历史记录'
        })
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'code': 500, 'msg': f'移除失败: {str(e)}'}), 500

@history.route('/history', methods=['DELETE'])
@login_required
def clear_history():
    try:
        PlayHistory.query.filter_by(user_id=current_user.id).delete()
        PlayCount.query.filter_by(user_id=current_user.id).delete()
        
        db.session.commit()
        
        return jsonify({
            'code': 200,
            'msg': '已清空所有历史记录'
        })
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'code': 500, 'msg': f'清空失败: {str(e)}'}), 500
