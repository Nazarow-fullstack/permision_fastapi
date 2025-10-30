from sqlalchemy import (Column, Integer, String, Date, ForeignKey, Table, Float,DateTime,Boolean,DECIMAL)
from sqlalchemy.orm import relationship, DeclarativeBase
import uuid
from datetime import datetime
from enum import Enum
from sqlalchemy import Enum as SqlEnum
class BaseModel(DeclarativeBase):
    pass


user_permision = Table(
    "user_permissions",
    BaseModel.metadata,
    Column("user_id", Integer, ForeignKey("users.id"),primary_key=True),
    Column("permission_id",Integer,ForeignKey("permisions.id"),primary_key=True)

)

user_role = Table(
    "user_roles",
    BaseModel.metadata,
    Column("user_id", Integer, ForeignKey("users.id"), primary_key=True),
    Column("role_id", Integer, ForeignKey("roles.id"), primary_key=True)
)


role_permision = Table(
    "role_permissions",
    BaseModel.metadata,
    Column("role_id", Integer, ForeignKey("roles.id"), primary_key=True),
    Column("permission_id", Integer, ForeignKey("permisions.id"), primary_key=True)
)


class UserModel(BaseModel):
    __tablename__ = "users"
    
    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    username = Column(String(100), unique=True, nullable=False)
    email = Column(String(100), unique=True, nullable=False)
    password = Column(String, nullable=False)
    is_superuser = Column(Boolean,default=False)

    
    user_session = relationship("SessionModel", back_populates="user")
    permission = relationship("PermisionModel",secondary=user_permision,back_populates="users")
    roles = relationship("RoleModel", secondary=user_role, back_populates="users")
    user_balance = relationship("BalanceModel", back_populates="user")
    user_transaction = relationship("TransactionModel", back_populates="user")

    def __repr__(self):
        return f"user {self.username}"



class SessionModel(BaseModel):
    __tablename__ = "sessions_table"
    
    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    token = Column(String, unique=True, nullable=False, default=str(uuid.uuid4()))
    created_at = Column(DateTime, default=datetime.now)
    user_id = Column(Integer, ForeignKey("users.id"), unique=True)
    
    user = relationship("UserModel", back_populates="user_session")


class PermisionModel(BaseModel):
    __tablename__ = "permisions"

    id = Column(Integer,primary_key=True,index=True,autoincrement=True)
    name = Column(String,unique=True,nullable=False)
    description = Column(String,nullable=True)
    created_at = Column(DateTime, default=datetime.now)

    users = relationship("UserModel",secondary=user_permision,back_populates="permission")
    roles = relationship("RoleModel", secondary=role_permision, back_populates="permissions")




class RoleModel(BaseModel):
    __tablename__ = "roles"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    name = Column(String(100), unique=True, nullable=False)
    description = Column(String, nullable=True)
    created_at = Column(DateTime, default=datetime.now)

    users = relationship("UserModel", secondary=user_role, back_populates="roles")
    permissions = relationship("PermisionModel", secondary=role_permision, back_populates="roles")







class BalanceModel(BaseModel):
    __tablename__ = "balance"
    
    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    balance = Column(DECIMAL(10,2))
    created_at = Column(DateTime, default=datetime.now)
    user_id = Column(Integer, ForeignKey("users.id"), unique=True)
    
    user = relationship("UserModel", back_populates="user_balance")


class Choisetransactionenum(Enum):
    coming = 'comming'
    consumption = 'consumption'
    

class TransactionModel(BaseModel):
    __tablename__ = "transactions"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    transaction_type = Column(SqlEnum(Choisetransactionenum), nullable=False)
    amount = Column(DECIMAL(10,2))
    transaction_date = Column(DateTime, default=datetime.now)
    description = Column(String)
    user_id = Column(Integer, ForeignKey("users.id"))


    user = relationship("UserModel", back_populates="user_transaction")