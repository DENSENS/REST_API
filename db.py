import os
from sqlalchemy import create_engine, Column, Integer, String, Float, ForeignKey, TIMESTAMP, Text
from sqlalchemy.orm import declarative_base, sessionmaker, relationship
from sqlalchemy.exc import SQLAlchemyError
from dotenv import load_dotenv

load_dotenv()

DB_HOST = os.getenv('FSTR_DB_HOST')
DB_PORT = os.getenv('FSTR_DB_PORT')
DB_LOGIN = os.getenv('FSTR_DB_LOGIN')
DB_PASS = os.getenv('FSTR_DB_PASS')
DB_NAME = os.getenv('FSTR_DB_NAME')
assert all([DB_HOST, DB_PORT, DB_LOGIN, DB_PASS, DB_NAME]), "DB environment variables are not fully set"

DATABASE_URI = f'postgresql://{DB_LOGIN}:{DB_PASS}@{DB_HOST}:{DB_PORT}/{DB_NAME}'

Base = declarative_base()

class User(Base):
    __tablename__ = 'users'
    id = Column(Integer, primary_key=True)
    email = Column(String(255), unique=True, nullable=False)
    name = Column(String(255), nullable=False)
    phone = Column(String(40), nullable=False)
    perevals = relationship("Pereval", back_populates="user")

class Pereval(Base):
    __tablename__ = 'pereval_added'
    id = Column(Integer, primary_key=True)
    date_added = Column(TIMESTAMP)
    title = Column(String(255), nullable=False)
    latitude = Column(Float, nullable=False)
    longitude = Column(Float, nullable=False)
    height = Column(Float, nullable=False)
    user_id = Column(Integer, ForeignKey('users.id'), nullable=False)
    status = Column(String(20), default='new', nullable=False)
    user = relationship("User", back_populates="perevals")
    images = relationship("PerevalImage", back_populates="pereval", cascade='all, delete-orphan')

class PerevalImage(Base):
    __tablename__ = 'pereval_images'
    id = Column(Integer, primary_key=True)
    pereval_id = Column(Integer, ForeignKey('pereval_added.id'), nullable=False)
    title = Column(String(255))
    img_url = Column(Text, nullable=False)
    pereval = relationship("Pereval", back_populates="images")

class DB:
    def __init__(self):
        self.engine = create_engine(DATABASE_URI)
        self.Session = sessionmaker(bind=self.engine)
        # Создать все таблицы если не существуют
        Base.metadata.create_all(self.engine)

    def add_pereval(self, user_info, pereval_info, images_list):
        session = self.Session()
        try:
            user = session.query(User).filter_by(email=user_info['email']).first()
            if not user:
                user = User(**user_info)
                session.add(user)
                session.flush()

            pereval = Pereval(
                user=user,
                status='new',
                **pereval_info
            )
            session.add(pereval)
            session.flush()

            for image in images_list:
                img = PerevalImage(
                    pereval_id=pereval.id,
                    img_url=image['img_url'],
                    title=image.get('title', '')
                )
                session.add(img)

            session.commit()
            return pereval.id, None
        except SQLAlchemyError as e:
            session.rollback()
            return None, str(e)
        finally:
            session.close()
