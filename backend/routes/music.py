import requests
from flask import Blueprint, request, jsonify
from flask_login import login_required, current_user

music = Blueprint('music', __name__)

@music.route('/songs', methods=['GET'])
@login_required
def get_songs():
    api_url = current_user.api_url
    
    if not api_url:
        return jsonify({'code': 400, 'msg': '请先配置API地址'}), 400
    
    try:
        response = requests.get(api_url, timeout=10)
        response.raise_for_status()
        data = response.json()
        
        if data.get('code') != 200:
            return jsonify({'code': 500, 'msg': data.get('msg', '获取音乐列表失败')}), 500
        
        songs = data.get('data', [])
        
        formatted_songs = []
        for song in songs:
            formatted_songs.append({
                'id': song.get('id'),
                'song': song.get('song', '未知歌曲'),
                'alias': song.get('alias', '未知专辑'),
                'sing': song.get('sing', '未知歌手'),
                'pic': song.get('pic', ''),
                'url': song.get('url', '')
            })
        
        return jsonify({
            'code': 200,
            'msg': 'success',
            'data': formatted_songs
        })
        
    except requests.exceptions.RequestException as e:
        return jsonify({'code': 500, 'msg': f'请求API失败: {str(e)}'}), 500
    except Exception as e:
        return jsonify({'code': 500, 'msg': f'处理数据失败: {str(e)}'}), 500
