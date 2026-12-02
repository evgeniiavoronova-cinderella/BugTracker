
import os

class Config:
    SECRET_KEY = os.environ.get('SECRET_KEY')

    SQLALCHEMY_DATABASE_URI = os.environ.get(
        'DATABASE_URL',
        'mysql+pymysql://root:@127.0.0.1:3306/bugtracker_db?charset=utf8mb4'
    )

    SQLALCHEMY_TRACK_MODIFICATIONS = False
