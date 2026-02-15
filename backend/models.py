from sqlalchemy import Column, Integer, String, Text
from database import Base

class Role(Base):
    __tablename__ = "roles"
    id = Column(Integer, primary_key=True)
    name = Column(String)
    level = Column(String)
    skills = Column(Text)

class Result(Base):
    __tablename__ = "results"
    id = Column(Integer, primary_key=True)
    role = Column(String)
    level = Column(String)
    match_percent = Column(Integer)
    matched_skills = Column(Text)
    missing_skills = Column(Text)
