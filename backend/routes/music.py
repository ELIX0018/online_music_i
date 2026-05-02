import requests
import hashlib
from flask import Blueprint, request, jsonify
from flask_login import login_required, current_user

music = Blueprint('music', __name__)

def detect_api_format(data):
    if data.get('JS_CSS_DATE') is not None:
        return 'kugou'
    if data.get('code') == 200:
        return 'standard'
    return 'unknown'

def format_standard_song(song):
    return {
        'id': song.get('id'),
        'song': song.get('song', '未知歌曲'),
        'alias': song.get('alias', '未知专辑'),
        'sing': song.get('sing', '未知歌手'),
        'pic': song.get('pic', ''),
        'url': song.get('url', ''),
        'type': 'standard'
    }

def format_kugou_song(song, index):
    filename = song.get('filename', '未知歌曲')
    parts = filename.split(' - ')
    song_name = parts[0] if len(parts) > 0 else filename
    artist = parts[1] if len(parts) > 1 else '未知歌手'
    
    return {
        'id': song.get('hash') or f'kugou_{index}',
        'song': song.get('title') or song_name,
        'alias': song.get('extra', {}).get('intro', '未知专辑') if isinstance(song.get('extra'), dict) else '未知专辑',
        'sing': artist,
        'pic': song.get('imgurl', ''),
        'url': '',
        'hash': song.get('hash', ''),
        'type': 'kugou'
    }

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
        
        api_format = detect_api_format(data)
        
        if api_format == 'kugou':
            songs = data.get('data', [])
            formatted_songs = []
            for index, song in enumerate(songs):
                formatted_songs.append(format_kugou_song(song, index))
            
            return jsonify({
                'code': 200,
                'msg': 'success',
                'data': formatted_songs,
                'api_type': 'kugou'
            })
        
        elif api_format == 'standard':
            if data.get('code') != 200:
                return jsonify({'code': 500, 'msg': data.get('msg', '获取音乐列表失败')}), 500
            
            songs = data.get('data', [])
            formatted_songs = []
            for song in songs:
                formatted_songs.append(format_standard_song(song))
            
            return jsonify({
                'code': 200,
                'msg': 'success',
                'data': formatted_songs,
                'api_type': 'standard'
            })
        
        else:
            return jsonify({'code': 500, 'msg': '无法识别的API格式'}), 500
        
    except requests.exceptions.RequestException as e:
        return jsonify({'code': 500, 'msg': f'请求API失败: {str(e)}'}), 500
    except Exception as e:
        return jsonify({'code': 500, 'msg': f'处理数据失败: {str(e)}'}), 500

@music.route('/songs/kugou', methods=['GET'])
@login_required
def get_kugou_songs():
    api_url = current_user.api_url
    
    if not api_url:
        return jsonify({'code': 400, 'msg': '请先配置API地址'}), 400
    
    try:
        response = requests.get(api_url, timeout=10)
        response.raise_for_status()
        data = response.json()
        
        songs = data.get('data', [])
        formatted_songs = []
        for index, song in enumerate(songs):
            formatted_songs.append(format_kugou_song(song, index))
        
        return jsonify({
            'code': 200,
            'msg': 'success',
            'data': formatted_songs,
            'api_type': 'kugou'
        })
        
    except requests.exceptions.RequestException as e:
        return jsonify({'code': 500, 'msg': f'请求API失败: {str(e)}'}), 500
    except Exception as e:
        return jsonify({'code': 500, 'msg': f'处理数据失败: {str(e)}'}), 500

@music.route('/song/play/<hash_value>', methods=['GET'])
@login_required
def get_song_play_info(hash_value):
    kugou_api_url = f'http://m.kugou.com/app/i/getSongInfo.php?cmd=playInfo&hash={hash_value}'
    
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
        'Referer': 'https://m.kugou.com/'
    }
    
    try:
        response = requests.get(kugou_api_url, headers=headers, timeout=10)
        response.raise_for_status()
        data = response.json()
        
        if data.get('status') != 1:
            return jsonify({'code': 500, 'msg': data.get('error', '获取播放信息失败')}), 500
        
        song_url = data.get('url', '')
        
        if not song_url:
            backup_url = data.get('backup_url', [])
            if backup_url and len(backup_url) > 0:
                song_url = backup_url[0]
        
        song_info = {
            'id': hash_value,
            'song': data.get('songName', '未知歌曲'),
            'alias': data.get('albumName', '未知专辑'),
            'sing': data.get('singerName', '未知歌手'),
            'pic': data.get('imgUrl', ''),
            'url': song_url,
            'hash': hash_value,
            'type': 'kugou',
            'fileSize': data.get('fileSize', 0),
            'duration': data.get('timeLength', 0)
        }
        
        if not song_url:
            return jsonify({'code': 500, 'msg': '暂无播放链接，请稍后重试'}), 500
        
        return jsonify({
            'code': 200,
            'msg': 'success',
            'data': song_info
        })
        
    except requests.exceptions.RequestException as e:
        return jsonify({'code': 500, 'msg': f'请求酷狗API失败: {str(e)}'}), 500
    except Exception as e:
        return jsonify({'code': 500, 'msg': f'处理数据失败: {str(e)}'}), 500


@music.route('/song/lyrics/<hash_value>', methods=['GET'])
@login_required
def get_song_lyrics(hash_value):
    kugou_lyrics_api_url = f'http://www.kugou.com/yy/index.php?r=play/getdata&hash={hash_value}'
    
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
        'Referer': 'https://www.kugou.com/'
    }
    
    try:
        response = requests.get(kugou_lyrics_api_url, headers=headers, timeout=10)
        response.raise_for_status()
        data = response.json()
        
        if data.get('status') != 1:
            return jsonify({
                'code': 404,
                'msg': '暂无歌词',
                'data': {
                    'lyrics': '',
                    'parsed_lyrics': []
                }
            })
        
        lyrics_data = data.get('data', {})
        raw_lyrics = lyrics_data.get('lyrics', '')
        
        parsed_lyrics = []
        if raw_lyrics:
            import re
            pattern = r'\[(\d{2}):(\d{2})\.(\d{2,3})\](.*?)(?=\[\d{2}:\d{2}\.|\Z)'
            matches = re.findall(pattern, raw_lyrics, re.DOTALL)
            
            for match in matches:
                minutes = int(match[0])
                seconds = int(match[1])
                milliseconds = int(match[2].ljust(3, '0'))
                text = match[3].strip()
                
                if text:
                    time_in_seconds = minutes * 60 + seconds + milliseconds / 1000
                    parsed_lyrics.append({
                        'time': time_in_seconds,
                        'text': text.replace('\r\n', '').replace('\n', '')
                    })
            
            parsed_lyrics.sort(key=lambda x: x['time'])
        
        return jsonify({
            'code': 200,
            'msg': 'success',
            'data': {
                'lyrics': raw_lyrics,
                'parsed_lyrics': parsed_lyrics
            }
        })
        
    except requests.exceptions.RequestException as e:
        return jsonify({
            'code': 500,
            'msg': f'请求歌词失败: {str(e)}',
            'data': {
                'lyrics': '',
                'parsed_lyrics': []
            }
        })
    except Exception as e:
        return jsonify({
            'code': 500,
            'msg': f'处理歌词数据失败: {str(e)}',
            'data': {
                'lyrics': '',
                'parsed_lyrics': []
            }
        })

@music.route('/api_type', methods=['GET'])
@login_required
def get_api_type():
    api_url = current_user.api_url
    
    if not api_url:
        return jsonify({'code': 200, 'msg': 'success', 'data': {'type': 'none', 'detected': False}})
    
    try:
        response = requests.get(api_url, timeout=10)
        response.raise_for_status()
        data = response.json()
        
        api_format = detect_api_format(data)
        
        return jsonify({
            'code': 200,
            'msg': 'success',
            'data': {
                'type': api_format,
                'detected': True,
                'description': get_api_description(api_format)
            }
        })
        
    except Exception as e:
        return jsonify({
            'code': 200,
            'msg': 'success',
            'data': {
                'type': 'unknown',
                'detected': False,
                'error': str(e)
            }
        })

def get_api_description(api_type):
    descriptions = {
        'standard': '标准格式API - 包含code=200和标准歌曲字段',
        'kugou': '酷狗格式API - 包含JS_CSS_DATE字段，需要通过hash获取播放链接',
        'unknown': '未知格式API',
        'none': '未配置API地址'
    }
    return descriptions.get(api_type, '未知格式API')

@music.route('/search', methods=['GET'])
@login_required
def search_songs():
    keyword = request.args.get('keyword', '').strip()
    page = request.args.get('page', 1, type=int)
    pagesize = request.args.get('pagesize', 20, type=int)
    
    if not keyword:
        return jsonify({'code': 400, 'msg': '请输入搜索关键词'}), 400
    
    try:
        import urllib.parse
        encoded_keyword = urllib.parse.quote(keyword)
        search_url = f'http://mobilecdn.kugou.com/api/v3/search/song?format=json&keyword={encoded_keyword}&page={page}&pagesize={pagesize}&showtype=1'
        
        response = requests.get(search_url, timeout=10)
        response.raise_for_status()
        data = response.json()
        
        if not isinstance(data, dict):
            return jsonify({'code': 500, 'msg': '搜索API返回格式异常'}), 500
        
        if data.get('status') != 1:
            return jsonify({'code': 500, 'msg': '搜索失败'}), 500
        
        songs = []
        total = 0
        
        search_data = data.get('data')
        
        if isinstance(search_data, dict):
            total = search_data.get('total', 0)
            info = search_data.get('info')
            
            if isinstance(info, dict):
                songs = info.get('group', [])
            elif isinstance(info, list):
                songs = info
        elif isinstance(search_data, list):
            songs = search_data
            total = len(songs)
        
        if not songs or not isinstance(songs, list):
            return jsonify({
                'code': 200,
                'msg': 'success',
                'data': [],
                'total': 0,
                'page': page,
                'pagesize': pagesize
            })
        
        formatted_songs = []
        for index, song in enumerate(songs):
            if not isinstance(song, dict):
                continue
            
            filename = song.get('filename', '未知歌曲')
            parts = filename.split(' - ')
            song_name = parts[0] if len(parts) > 0 else filename
            artist = parts[1] if len(parts) > 1 else '未知歌手'
            
            formatted_songs.append({
                'id': song.get('hash') or f'search_{index}',
                'song': song.get('songname') or song_name,
                'alias': '未知专辑',
                'sing': artist,
                'pic': '',
                'url': '',
                'hash': song.get('hash', ''),
                'filename': filename,
                'type': 'kugou',
                'source': 'search'
            })
        
        if total == 0:
            total = len(formatted_songs)
        
        return jsonify({
            'code': 200,
            'msg': 'success',
            'data': formatted_songs,
            'total': total,
            'page': page,
            'pagesize': pagesize
        })
        
    except requests.exceptions.RequestException as e:
        return jsonify({'code': 500, 'msg': f'搜索请求失败: {str(e)}'}), 500
    except Exception as e:
        return jsonify({'code': 500, 'msg': f'处理搜索数据失败: {str(e)}'}), 500

@music.route('/search/play', methods=['POST'])
@login_required
def record_search_play():
    from datetime import datetime
    from models import SearchPlayCount
    from extensions import db
    
    data = request.get_json()
    
    if not data or not data.get('hash'):
        return jsonify({'code': 400, 'msg': '请提供歌曲hash'}), 400
    
    song_hash = data.get('hash')
    song_name = data.get('song', '未知歌曲')
    song_alias = data.get('alias', '')
    song_sing = data.get('sing', '')
    song_pic = data.get('pic', '')
    song_url = data.get('url', '')
    
    try:
        search_play_count = SearchPlayCount.query.filter_by(
            user_id=current_user.id,
            song_hash=song_hash
        ).first()
        
        if search_play_count:
            search_play_count.play_count += 1
            search_play_count.last_played_at = datetime.utcnow()
            search_play_count.song_name = song_name
            search_play_count.song_alias = song_alias
            search_play_count.song_sing = song_sing
            search_play_count.song_pic = song_pic
            search_play_count.song_url = song_url
        else:
            search_play_count = SearchPlayCount(
                user_id=current_user.id,
                song_hash=song_hash,
                song_name=song_name,
                song_alias=song_alias,
                song_sing=song_sing,
                song_pic=song_pic,
                song_url=song_url
            )
            db.session.add(search_play_count)
        
        db.session.commit()
        
        return jsonify({
            'code': 200,
            'msg': '搜索播放记录已更新'
        })
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'code': 500, 'msg': f'记录搜索播放失败: {str(e)}'}), 500

@music.route('/search/ranking', methods=['GET'])
@login_required
def get_search_ranking():
    from models import SearchPlayCount
    
    try:
        limit = request.args.get('limit', 100, type=int)
        
        search_play_counts = SearchPlayCount.query.filter_by(
            user_id=current_user.id
        ).order_by(SearchPlayCount.play_count.desc(), SearchPlayCount.last_played_at.desc()).limit(limit).all()
        
        formatted_ranking = []
        for item in search_play_counts:
            formatted_ranking.append({
                'id': item.id,
                'song_hash': item.song_hash,
                'song': item.song_name,
                'alias': item.song_alias,
                'sing': item.song_sing,
                'pic': item.song_pic,
                'url': item.song_url,
                'hash': item.song_hash,
                'type': 'kugou',
                'play_count': item.play_count,
                'last_played_at': item.last_played_at.isoformat() if item.last_played_at else None
            })
        
        return jsonify({
            'code': 200,
            'msg': 'success',
            'data': formatted_ranking
        })
        
    except Exception as e:
        return jsonify({'code': 500, 'msg': f'获取搜索排行失败: {str(e)}'}), 500
