import uuid
from fastapi import APIRouter, Depends, HTTPException, status, Response,Request
from .schemas import *
from sqlalchemy.orm import Session
from db_config import get_my_db
from .helpers import *
from .models import UserModel,SessionModel,RoleModel,PermisionModel,BalanceModel,TransactionModel
from .permissions import *
from datetime import datetime


account_app = APIRouter()


@account_app.post("/register")
async def register_view(user_data:UserSchema,db:Session = Depends(get_my_db)):
    hashed_password = hash_password(user_data.password)
    user =  UserModel(username = user_data.username,email=user_data.email,password=hashed_password)
    db.add(user)
    db.commit()
    db.refresh(user)
    return f'User created succesfully'



@account_app.post("/login")
async def login_view(user_data: LoginSchema, response: Response, db: Session = Depends(get_my_db)):
    user = authenticate(user_data.username, user_data.password)
    if not user:
        raise HTTPException(status_code=400, detail="Username or password is incorrect")

    existing_session = db.query(SessionModel).filter(SessionModel.user_id == user.id).first()
    if existing_session:
        db.delete(existing_session)
        db.commit()
        response.delete_cookie("session_key")

    
    token = str(uuid.uuid4())
    new_session = SessionModel(token=token, user_id=user.id)
    db.add(new_session)
    db.commit()
    response.set_cookie(key="session_key", value=token, httponly=True)

    return {"message": "Logged in successfully"}


@account_app.post("/logout",dependencies=[Depends(is_authenticated)])
async def logout_view(response:Response,request:Request,db:Session = Depends(get_my_db)):
    session_key = request.cookies.get("session_key")
    session = db.query(SessionModel).filter(SessionModel.token == session_key).first()
    
    if session:
        db.delete(session)
        db.commit()
        response.delete_cookie("session_key")
        return {"message": "User logged out"}
    return {"message":"Not logged in user"}



@account_app.post("/addrole",dependencies=[Depends(is_authenticated)])
def add_role(user_data: AddRolesScehams, db: Session = Depends(get_my_db)):

    roles = db.query(RoleModel).filter(RoleModel.name == user_data.name).first()

    if roles:
        raise ValueError("Allakay inxel role hast")
    
    rols = RoleModel(name=user_data.name,description=user_data.description)
    db.add(rols)
    db.commit()
    db.refresh(rols)

    return f'Role Created succesfully'



# @account_app.post("/add-permission-to-user")
# async def add_permission(data:AddPermissionSchemas,db:Session = Depends(get_my_db),_None=Depends(hash_permission("is_superuser"))):
#     user = db.query(UserModel).filter(UserModel.id==data.user_id).first()
#     if not user:
#         return HTTPException(status_code=400,detail="user not found")
#     permission = db.query(PermisionModel).filter(PermisionModel.id.in_(data.permission)).all()
#     for per in permission:
#         if per not in user.permission:
#             user.permission.append(per)
#             db.add(user)
#             db.commit()
#             db.refresh(user)
#             print(permission)
#             return{"message":"created permission succesfully"}


@account_app.post("/add-permission-to-user")
async def add_user_to_permission(data: AddPermissionSchemas, db: Session = Depends(get_my_db), _:None=Depends(has_permission("is_superuser"))):
    user = db.query(UserModel).filter(UserModel.id == data.user_id).first()
    if not user:
        return HTTPException(status_code=400,detail="Пользователь не найден!")
    permission = db.query(PermisionModel).filter(PermisionModel.id.in_(data.permission)).all()
    for per in permission:
        if per not in user.permission:
            user.permission.append(per)
    db.add(user)
    db.commit()
    db.refresh(user)
    return {"message":"Приватный эндпойнт!"}

@account_app.post("/add-permission-to-role", dependencies=[Depends(has_permission("is_superuser"))])
async def add_permission_to_role(data: AddPermissionToRoleSchema, db: Session = Depends(get_my_db)):
  
    role = db.query(RoleModel).filter(RoleModel.id == data.role_id).first()
    if not role:
        raise HTTPException(status_code=404, detail="Роль не найдена")

    permissions = db.query(PermisionModel).filter(PermisionModel.id.in_(data.permission_ids)).all()
    if not permissions:
        raise HTTPException(status_code=404, detail="Пермишены не найдены")

    for perm in permissions:
        if perm not in role.permissions:
            role.permissions.append(perm)

    db.add(role)
    db.commit()
    db.refresh(role)
    return {"message": f"Пермишены успешно добавлены к роли '{role.name}'"}



@account_app.post("/add-role-to-user", dependencies=[Depends(has_permission("is_superuser"))])
async def add_role_to_user(data: AddRoleToUserSchemas, db: Session = Depends(get_my_db)):
    user = db.query(UserModel).filter(UserModel.id == data.user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="Пользователь не найден")

    role = db.query(RoleModel).filter(RoleModel.id == data.role_id).first()
    if not role:
        raise HTTPException(status_code=404, detail="Роль не найдена")

    if role not in user.roles:
        user.roles.append(role)
        db.add(user)
        db.commit()
        db.refresh(user)
        return {"message": f"Роль '{role.name}' успешно добавлена пользователю '{user.username}'"}

    return {"message": "У пользователя уже есть эта роль"}



    



@account_app.post("/transaction")
async def create_transaction(user_data: TransactionSchema,current_user: UserModel = Depends(is_authenticated),db: Session = Depends(get_my_db)):
    balance = db.query(BalanceModel).filter(BalanceModel.user_id == current_user.id).first()

    if not balance:
        balance = BalanceModel(user_id=current_user.id, balance=Decimal("0.00"))
        db.add(balance)
        db.commit()
        db.refresh(balance)

    if user_data.transaction_type == Choisetransactionenum.coming:
        balance.balance += user_data.amount

    elif user_data.transaction_type == Choisetransactionenum.consumption:
        if balance.balance < user_data.amount:
            raise HTTPException(status_code=400, detail="Balance kofi nest")
        balance.balance -= user_data.amount

    transaction = TransactionModel(transaction_type=user_data.transaction_type,amount=user_data.amount,description=user_data.description,user_id=current_user.id,transaction_date=datetime.now())
    db.add(transaction)
    db.commit()
    db.refresh(transaction)

    return {
        "message": "Transaction created successfully",
        "balance": float(balance.balance)
    }



@account_app.post("/balance")
async def get_balance(current_user:UserModel = Depends(is_authenticated),db:Session = Depends(get_my_db)):
    balance = db.query(BalanceModel).filter(BalanceModel.user_id == current_user.id).first()
    if not balance:
        raise HTTPException(status_code=404, detail="Balance not found")
    return {"balance": float(balance.balance)}




@account_app.post("/my-transactions")
async def get_transactions(current_user:UserModel = Depends(is_authenticated),db:Session = Depends(get_my_db)):

    transaction = db.query(TransactionModel).filter(TransactionModel.user_id == current_user.id).all()

    return transaction



@account_app.post("/create-permission")
async def create_permission(data: PermisionSchemas, db: Session = Depends(get_my_db),_: None = Depends(has_permission("is_superuser"))):
    res = db.query(PermisionModel).filter(PermisionModel.name == data.name).first()
    if res:
        raise HTTPException(status_code=400, detail="Inxel permission vujud dorad")

    new_permission = PermisionModel(name=data.name,description=data.description)

    db.add(new_permission)
    db.commit()
    db.refresh(new_permission)

    return {"message": "Permission created succesfully"}


# @account_app.get("/balance/all")
# async def get_all_balances(db: Session = Depends(get_my_db),_:None=Depends(has_permission("read_balance"))):
   
#     balances = (db.query(UserModel.id, UserModel.username, BalanceModel.balance).join(BalanceModel, BalanceModel.user_id == UserModel.id).all())

#     if not balances:
#         raise HTTPException(status_code=404, detail="Balance not fount!")

#     result = []
#     for user_id, username, balance in balances:
#         result.append({
#             "id": user_id,
#             "username": username,
#             "balance": float(balance) 
#         })

#     return {"balances": result}


@account_app.get("/balance/all")
async def get_all_balances(
    db: Session = Depends(get_my_db),_: None = Depends(has_permission("read_balance"))):


    balances = (db.query(UserModel.id, UserModel.username, BalanceModel.balance).join(BalanceModel, BalanceModel.user_id == UserModel.id).all())

    if not balances:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,detail="Balances not found!")

    result = []
    for user_id, username, balance in balances:
        result.append({
            "id": user_id,
            "username": username,
            "balance": float(balance) 
        })

    return {"balances": result}


@account_app.put("/balance/update")
async def update_balance(data: UpdateBalanceSchema,db: Session = Depends(get_my_db),_: None = Depends(has_permission("is_superuser"))):
    
    balance = db.query(BalanceModel).filter(BalanceModel.user_id == data.user_id).first()

    if not balance:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,detail=f"Balance for user_id={data.user_id} not found")

    
    balance.balance = data.amount
    db.commit()
    db.refresh(balance)

    user = db.query(UserModel).filter(UserModel.id == data.user_id).first()

    return {
        "message": f"Balance updated successfully for {user.username}",
        "user_id": user.id,
        "username": user.username,
        "new_balance": float(balance.balance)
    }