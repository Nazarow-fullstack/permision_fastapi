from pydantic import BaseModel,field_validator,model_validator,EmailStr

from sqlalchemy import (Column, Integer, String, Date, ForeignKey, Table, Float,DateTime,DECIMAL)
from decimal import Decimal 

from .models import Choisetransactionenum
from decimal import Decimal 

class UserSchema(BaseModel):
    username:str
    email:EmailStr
    
    role:str
    password:str
    confirm:str

    @field_validator("password")
    def password_validator(value):
        if len(value) < 6:
            raise ValueError("Password must be at last 6 character")
        return value
    
    # @model_validator(mode="before")
    # def not_null_validator(value):
    #     for key in value:
    #         if not value(key) or value[key]=="":
    #             raise ValueError("Fields are required")
    #         return value
        
    
    @model_validator(mode="before")
    def password(value):
        if value['password'] != value['confirm']:
            raise ValueError('Parol Ne sovpadaet')
        return value
    


class LoginSchema(BaseModel):
    username:str
    password:str


class AddRolesScehams(BaseModel):
    name:str
    description:str


class AddPermissionSchemas(BaseModel):
    user_id:int
    permission:list[int]


class AddRoleToUserSchemas(BaseModel):
    user_id: int
    role_id: int


class AddPermissionToRoleSchema(BaseModel):
    role_id: int                   
    permission_ids: list[int]         


class TransactionSchema(BaseModel):
    transaction_type: Choisetransactionenum
    amount: Decimal
    description: str

class BalanceSchema(BaseModel):
    balance: Decimal


class PermisionSchemas(BaseModel):
    name: str
    description: str


class UpdateBalanceSchema(BaseModel):
    user_id: int
    amount: float  