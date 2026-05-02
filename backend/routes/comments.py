import random
from datetime import datetime
from flask import Blueprint, request, jsonify
from flask_login import login_required, current_user
from extensions import db
from models import Comment, CommentLike, User

comments = Blueprint('comments', __name__)

def format_comment(comment, current_user_id=None):
    user = User.query.get(comment.user_id)
    is_liked = False
    if current_user_id:
        is_liked = CommentLike.query.filter_by(
            user_id=current_user_id,
            comment_id=comment.id
        ).first() is not None
    
    return {
        'id': comment.id,
        'user_id': comment.user_id,
        'username': user.username if user else '匿名用户',
        'song_name': comment.song_name,
        'song_id': comment.song_id,
        'song_pic': comment.song_pic,
        'song_url': comment.song_url,
        'song_sing': comment.song_sing,
        'content': comment.content,
        'parent_id': comment.parent_id,
        'like_count': comment.like_count,
        'is_liked': is_liked,
        'created_at': comment.created_at.isoformat() if comment.created_at else None
    }

@comments.route('/comments/<song_name>', methods=['GET'])
@login_required
def get_comments(song_name):
    import urllib.parse
    decoded_song_name = urllib.parse.unquote(song_name)
    
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 20, type=int)
    
    try:
        pagination = Comment.query.filter_by(
            song_name=decoded_song_name,
            parent_id=None
        ).order_by(
            Comment.like_count.desc(),
            Comment.created_at.desc()
        ).paginate(page=page, per_page=per_page, error_out=False)
        
        comments_list = []
        for comment in pagination.items:
            formatted_comment = format_comment(comment, current_user.id)
            
            replies = Comment.query.filter_by(parent_id=comment.id).order_by(Comment.created_at.asc()).all()
            formatted_comment['replies'] = [format_comment(reply, current_user.id) for reply in replies]
            
            comments_list.append(formatted_comment)
        
        return jsonify({
            'code': 200,
            'msg': 'success',
            'data': {
                'comments': comments_list,
                'total': pagination.total,
                'page': page,
                'per_page': per_page,
                'pages': pagination.pages
            }
        })
        
    except Exception as e:
        return jsonify({'code': 500, 'msg': f'获取评论失败: {str(e)}'}), 500

@comments.route('/comments', methods=['POST'])
@login_required
def create_comment():
    data = request.get_json()
    
    if not data or not data.get('content'):
        return jsonify({'code': 400, 'msg': '请输入评论内容'}), 400
    
    song_name = data.get('song_name')
    if not song_name:
        return jsonify({'code': 400, 'msg': '请提供歌曲名称'}), 400
    
    content = data.get('content').strip()
    if len(content) == 0:
        return jsonify({'code': 400, 'msg': '评论内容不能为空'}), 400
    if len(content) > 500:
        return jsonify({'code': 400, 'msg': '评论内容不能超过500字'}), 400
    
    try:
        comment = Comment(
            user_id=current_user.id,
            song_name=song_name,
            song_id=data.get('song_id'),
            song_pic=data.get('song_pic'),
            song_url=data.get('song_url'),
            song_sing=data.get('song_sing'),
            content=content,
            parent_id=data.get('parent_id')
        )
        
        db.session.add(comment)
        db.session.commit()
        
        formatted_comment = format_comment(comment, current_user.id)
        
        return jsonify({
            'code': 200,
            'msg': '评论发表成功',
            'data': formatted_comment
        })
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'code': 500, 'msg': f'发表评论失败: {str(e)}'}), 500

@comments.route('/comments/<int:comment_id>/like', methods=['POST'])
@login_required
def toggle_like(comment_id):
    try:
        comment = Comment.query.get(comment_id)
        if not comment:
            return jsonify({'code': 404, 'msg': '评论不存在'}), 404
        
        existing_like = CommentLike.query.filter_by(
            user_id=current_user.id,
            comment_id=comment_id
        ).first()
        
        if existing_like:
            db.session.delete(existing_like)
            comment.like_count = max(0, comment.like_count - 1)
            is_liked = False
        else:
            like = CommentLike(user_id=current_user.id, comment_id=comment_id)
            db.session.add(like)
            comment.like_count += 1
            is_liked = True
        
        db.session.commit()
        
        return jsonify({
            'code': 200,
            'msg': 'success',
            'data': {
                'comment_id': comment_id,
                'like_count': comment.like_count,
                'is_liked': is_liked
            }
        })
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'code': 500, 'msg': f'操作失败: {str(e)}'}), 500

@comments.route('/comments/random', methods=['GET'])
def get_random_comment():
    try:
        total_comments = Comment.query.filter_by(parent_id=None).count()
        
        if total_comments == 0:
            return jsonify({
                'code': 200,
                'msg': '暂无评论',
                'data': None
            })
        
        random_offset = random.randint(0, total_comments - 1)
        comment = Comment.query.filter_by(parent_id=None).offset(random_offset).first()
        
        if comment:
            formatted_comment = format_comment(comment)
            
            return jsonify({
                'code': 200,
                'msg': 'success',
                'data': {
                    'comment': formatted_comment,
                    'song_name': comment.song_name,
                    'song_url': comment.song_url,
                    'song_pic': comment.song_pic,
                    'song_sing': comment.song_sing,
                    'song_id': comment.song_id
                }
            })
        else:
            return jsonify({
                'code': 200,
                'msg': '暂无评论',
                'data': None
            })
        
    except Exception as e:
        return jsonify({'code': 500, 'msg': f'获取随机评论失败: {str(e)}'}), 500

@comments.route('/comments/latest', methods=['GET'])
def get_latest_comments():
    try:
        limit = request.args.get('limit', 10, type=int)
        
        comments_list = Comment.query.filter_by(
            parent_id=None
        ).order_by(
            Comment.created_at.desc()
        ).limit(limit).all()
        
        formatted_comments = []
        for comment in comments_list:
            formatted_comments.append(format_comment(comment))
        
        return jsonify({
            'code': 200,
            'msg': 'success',
            'data': formatted_comments
        })
        
    except Exception as e:
        return jsonify({'code': 500, 'msg': f'获取最新评论失败: {str(e)}'}), 500

@comments.route('/comments/<int:comment_id>', methods=['DELETE'])
@login_required
def delete_comment(comment_id):
    try:
        comment = Comment.query.get(comment_id)
        if not comment:
            return jsonify({'code': 404, 'msg': '评论不存在'}), 404
        
        if comment.user_id != current_user.id:
            return jsonify({'code': 403, 'msg': '无权限删除此评论'}), 403
        
        replies = Comment.query.filter_by(parent_id=comment_id).all()
        for reply in replies:
            db.session.delete(reply)
        
        db.session.delete(comment)
        db.session.commit()
        
        return jsonify({
            'code': 200,
            'msg': '评论已删除'
        })
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'code': 500, 'msg': f'删除评论失败: {str(e)}'}), 500
