from fastapi import Depends,Request,Response,HTTPException,status
from db_config import get_my_db
from .models import SessionModel,UserModel
from sqlalchemy.orm import joinedload
from sqlalchemy.orm import Session

def is_authenticated(request:Request):
    credentials_error = HTTPException(status_code=status.HTTP_401_UNAUTHORIZED,detail="Not Authorized")
    session_db = get_my_db()
    db = next(session_db)
    session = request.cookies.get("session_key")
    if session:
        token = db.query(SessionModel).options(joinedload(SessionModel.user).joinedload(UserModel.permission)).filter(SessionModel.token == session).first()
        if token:
            return token.user
        raise credentials_error
    return credentials_error



# # def is_authenticated(request: Request):
# #     credentials_error = HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Not Authorized")
# #     session_db = get_my_db()
# #     db = next(session_db)
# #     session = request.cookies.get("session_key")

# #     if not session:
# #         raise credentials_error

# #     token = db.query(SessionModel).options(
# #         joinedload(SessionModel.user).joinedload(UserModel.permission)
# #     ).filter(SessionModel.token == session).first()

# #     if not token:
# #         raise credentials_error

# #     return token.user



# # def hash_permission(permission):
# #     def inner(current_user = Depends(is_authenticated)):
# #         if current_user.is_superuser:
# #             return True
# #         for perm in current_user.permission:
# #             if perm.name == permission:
# #                 return True
# #             else:
# #                 raise HTTPException(status_code=403,detail="You don't acces to this endpoint")

# #     return inner


# # def has_permission(permission):
# #     def inner(current_user:UserModel = Depends(is_authenticated)):
# #         if "is_superuser":
# #             return True
# #         print(current_user)
# #         for perm in current_user.permission:
# #             if perm.name == permission:
# #                 return True
# #         else:
# #             raise HTTPException(status_code=403,detail="У вас нет доступа к этому эндпоинту ")
# #     return inner


# # def has_permission(permission):
# #     def inner(current_user: UserModel = Depends(is_authenticated)):
# #         if current_user.is_superuser:
# #             return True

# #         # ҷамъ кардани ҳамаи permission-ҳои user аз худи user ва аз roles
# #         user_permissions = set()

# #         for perm in current_user.permission:
# #             user_permissions.add(perm.name)

# #         for role in current_user.roles:
# #             for perm in role.permissions:
# #                 user_permissions.add(perm.name)

# #         if permission in user_permissions:
# #             return True

# #         raise HTTPException(status_code=403, detail="У вас нет доступа к этому эндпоинту ")
# #     return inner


# def has_permission(permission):
#     def inner(current_user: UserModel = Depends(is_authenticated)):
#         if current_user.is_superuser:
#             return True  # суперадмин метавонад ҳама корҳоро кунад

#         user_permissions = set()

#         for perm in getattr(current_user, "permission", []):
#             user_permissions.add(perm.name)

#         for role in getattr(current_user, "roles", []):
#             for perm in getattr(role, "permissions", []):
#                 user_permissions.add(perm.name)

#         if permission in user_permissions:
#             return True
#         raise HTTPException(status_code=403, detail="У вас нет доступа к этому эндпоинту")
#     return inner

####

def has_permission(permission_name: str):
    def inner(
        db: Session = Depends(get_my_db),
        current_user: UserModel = Depends(is_authenticated)
    ):
        user = db.query(UserModel).filter(UserModel.id == current_user.id).first()
        if not user:
            raise HTTPException(status_code=404, detail="User not found")

        if user.is_superuser:
            return True

        user_permissions = set()

        for perm in getattr(user, "permission", []):
            user_permissions.add(perm.name)

        for role in getattr(user, "roles", []):
            for perm in getattr(role, "permissions", []):
                user_permissions.add(perm.name)

        if permission_name not in user_permissions:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="У вас нет доступа к этому ресурсу"
            )
        return True
    return inner



# def has_role(role: str):
#     def inner(current_user: UserModel = Depends(is_authenticated)):
#         if current_user.is_superuser:
#             return True  # суперадмин метавонад ҳама чизро бинад

#         user_roles = {r.name for r in current_user.roles}

#         if role in user_roles:
#             return True

#         raise HTTPException(
#             status_code=status.HTTP_403_FORBIDDEN,
#             detail=f"У вас нет доступа к этому эндпоинту. Требуется роль '{role}'"
#         )

#     return inner


###

