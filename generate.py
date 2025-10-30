from accounts.models import PermisionModel


def generate_model_level_permissions(models, db_session):
    permision = []
    actions = ["read","add","edit","delete"]


    for model in models:
        for action in actions:    
            permision.append(
                {
                    "name": f"{action}_{model}",
                    "description": f"can {action}_{model}"
                }
            )    

    db_session.execute(PermisionModel.__table__.insert(),permision)
    db_session.commit() 