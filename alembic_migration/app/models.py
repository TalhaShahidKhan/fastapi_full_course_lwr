from datetime import datetime
from sqlalchemy.orm import declarative_base
from sqlalchemy import BigInteger, Column, String, DateTime

DBModel=declarative_base()


class StudentTable(DBModel):
    __tablename__="students"
    id=Column(BigInteger,primary_key=True,index=True)
    name=Column(String(100),nullable=False)
    created_at=Column(DateTime,default=datetime.now)

