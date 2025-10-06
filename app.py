from flask import Flask
from flask_jwt_extended import JWTManager
from flask_migrate import Migrate
from flask_limiter import Limiter
from flask_limiter.util import get_remote_address
from flask_talisman import  Talisman
from dotenv import load_dotenv
import os
from models import db
from routes import bp
from adapter import MockBankAdapter
from notifier import AuthorityNotifier

load_dotenv()
# print("DATABASE_URL:", os.getenv("DATABASE_URL"))

def create_app():
    app = Flask(__name__)
    app.config.from_pyfile("config.py")
    
    # loading environment variables
    app.config['SQLALCHEMY_DATABASE_URI'] = os.getenv('DATABASE_URL')
    app.config['JWT_SECRET_KEY'] = os.getenv('JWT_SECRET')
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
    app.config['DEBUG'] = os.getenv('DEBUG', 'False').lower() == 'true'
    app.config['RATELIMIT_DEFAULT'] = os.getenv('RATELIMIT_DEFAULT', '5 per minute')
    
    # initializing extensions
    db.init_app(app)
    Migrate(app, db)
    JWTManager(app)
    limiter = Limiter(
        key_func=get_remote_address,
    )
    limiter.init_app(app)
    Talisman(app, force_https=False) # allows HTTP access for hackathon demonstration
    
    # for mock adapter
    app.config["BANK_ADAPTER"] = MockBankAdapter()
    app.config["AUTHORITY_NOTIFIER"] = AuthorityNotifier()
    
    
    # blueprint registration
    app.register_blueprint(bp, url_prefix="/api")
    
    return app
    
    