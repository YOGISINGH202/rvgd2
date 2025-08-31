from sqlalchemy import Column, Integer, String, Text, Float
from sqlalchemy.orm import relationship
from geoalchemy2 import Geometry
from config.database import Base

class POI(Base):
    __tablename__ = 'pois'

    id = Column(Integer, primary_key=True)
    name = Column(String(length=255), nullable=False)
    description = Column(Text, nullable=True)
    category = Column(String(length=100), nullable=True)
    lat = Column(Float, nullable=False)
    lng = Column(Float, nullable=False)
    address = Column(Text, nullable=True)
    opening_hours = Column(String(length=255), nullable=True)
    entry_fee = Column(String(length=100), nullable=True)
    contact_info = Column(String(length=255), nullable=True)
    website = Column(String(length=255), nullable=True)
    image_url = Column(String(length=500), nullable=True)
    location = Column(Geometry(geometry_type='POINT', srid=4326), nullable=False)
    audio_url = Column(String)

    # Relationships
    posts = relationship("Post", back_populates="poi")
