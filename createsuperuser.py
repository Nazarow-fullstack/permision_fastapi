import getpass
from accounts.models import UserModel
from db_config import get_my_db
from accounts.helpers import hash_password



def createsuperuser():
    username = input('username: ')
    email = input("email: ")
    password = getpass.getpass("Paswword: ")
    confirm = getpass.getpass("confirm_paswword: ")
    if not email or email =="":
        email = "admin@admin.com"
    if username and password == confirm:
        session = get_my_db()
        db = next(session)
        user_exists = db.query(UserModel).filter(UserModel.username == username).first()
        if user_exists:
            return "User already exists! "
        pas_hash = hash_password(password)
        user = UserModel(username=username, email=email,password=pas_hash,is_superuser=True)
        db.add(user)
        db.commit()
        db.refresh(user)
        return "Superuser created succesfully"
    
if __name__ == '__main__':
    createsuperuser()