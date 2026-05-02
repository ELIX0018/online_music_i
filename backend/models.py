from datetime import datetime
from flask_login import UserMixin
from extensions import db

class User(UserMixin, db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(64), index=True, unique=True, nullable=False)
    password_hash = db.Column(db.String(256), nullable=False)
    api_url = db.Column(db.String(512))
    favorites = db.relationship('Favorite', backref='user', lazy='dynamic')
    play_history = db.relationship('PlayHistory', backref='user', lazy='dynamic')
    play_counts = db.relationship('PlayCount', backref='user', lazy='dynamic')
    search_play_counts = db.relationship('SearchPlayCount', backref='user', lazy='dynamic')
    comments = db.relationship('Comment', backref='user', lazy='dynamic')
    comment_likes = db.relationship('CommentLike', backref='user', lazy='dynamic')
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

class Favorite(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    song_id = db.Column(db.Integer, nullable=False)
    song_name = db.Column(db.String(256), nullable=False)
    song_alias = db.Column(db.String(256))
    song_sing = db.Column(db.String(256))
    song_pic = db.Column(db.String(512))
    song_url = db.Column(db.String(512))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

class PlayHistory(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    song_id = db.Column(db.Integer, nullable=False)
    song_name = db.Column(db.String(256), nullable=False)
    song_alias = db.Column(db.String(256))
    song_sing = db.Column(db.String(256))
    song_pic = db.Column(db.String(512))
    song_url = db.Column(db.String(512))
    played_at = db.Column(db.DateTime, default=datetime.utcnow)

class PlayCount(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    song_id = db.Column(db.Integer, nullable=False)
    song_name = db.Column(db.String(256), nullable=False)
    song_alias = db.Column(db.String(256))
    song_sing = db.Column(db.String(256))
    song_pic = db.Column(db.String(512))
    song_url = db.Column(db.String(512))
    play_count = db.Column(db.Integer, default=1)
    last_played_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    __table_args__ = (db.UniqueConstraint('user_id', 'song_id', name='_user_song_uc'),)

class SearchPlayCount(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    song_hash = db.Column(db.String(64), nullable=False)
    song_name = db.Column(db.String(256), nullable=False)
    song_alias = db.Column(db.String(256))
    song_sing = db.Column(db.String(256))
    song_pic = db.Column(db.String(512))
    song_url = db.Column(db.String(512))
    play_count = db.Column(db.Integer, default=1)
    last_played_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    __table_args__ = (db.UniqueConstraint('user_id', 'song_hash', name='_user_search_song_uc'),)

class Comment(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    song_name = db.Column(db.String(256), nullable=False)
    song_id = db.Column(db.String(128))
    song_pic = db.Column(db.String(512))
    song_url = db.Column(db.String(512))
    song_sing = db.Column(db.String(256))
    content = db.Column(db.Text, nullable=False)
    parent_id = db.Column(db.Integer, db.ForeignKey('comment.id'))
    like_count = db.Column(db.Integer, default=0)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    replies = db.relationship('Comment', backref=db.backref('parent', remote_side=[id]), lazy='dynamic')
    likes = db.relationship('CommentLike', backref='comment', lazy='dynamic', cascade='all, delete-orphan')

class CommentLike(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    comment_id = db.Column(db.Integer, db.ForeignKey('comment.id'), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    __table_args__ = (db.UniqueConstraint('user_id', 'comment_id', name='_user_comment_like_uc'),)
