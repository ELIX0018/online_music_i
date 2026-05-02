from flask import Flask
from flask_cors import CORS
from config import Config
from extensions import db, login_manager

def create_app(config_class=Config):
    app = Flask(__name__)
    app.config.from_object(config_class)
    
    CORS(app, supports_credentials=True)
    db.init_app(app)
    login_manager.init_app(app)
    login_manager.login_view = 'auth.login'
    login_manager.session_protection = 'strong'
    
    from routes.auth import auth as auth_blueprint
    app.register_blueprint(auth_blueprint, url_prefix='/api')
    
    from routes.music import music as music_blueprint
    app.register_blueprint(music_blueprint, url_prefix='/api')
    
    from routes.favorites import favorites as favorites_blueprint
    app.register_blueprint(favorites_blueprint, url_prefix='/api')
    
    from routes.share import share as share_blueprint
    app.register_blueprint(share_blueprint, url_prefix='/api')
    
    from routes.history import history as history_blueprint
    app.register_blueprint(history_blueprint, url_prefix='/api')
    
    from routes.comments import comments as comments_blueprint
    app.register_blueprint(comments_blueprint, url_prefix='/api')
    
    with app.app_context():
        from models import User, Comment, CommentLike
        db.create_all()
    
    @login_manager.user_loader
    def load_user(user_id):
        from models import User
        return User.query.get(int(user_id))
    
    return app

if __name__ == '__main__':
    app = create_app()
    app.run(debug=True, host='0.0.0.0', port=5000)
