from flask import Flask
from application.database import db
from application.models import User , Role , Appointment
from application.resources import api
from flask_security import hash_password
from application.config import LocalDevelopmentConfig
from flask_security import Security , SQLAlchemyUserDatastore
# Removed the import here to avoid circular import

def create_app():
    app = Flask(__name__)
    app.config.from_object(LocalDevelopmentConfig)
    db.init_app(app)
    api.init_app(app)
    datastore = SQLAlchemyUserDatastore(db , User , Role)
    app.security = Security(app,datastore)
    app.app_context().push()
    return app

app = create_app()

# Import routes after app is created
from application.routes import *
from datetime import date, datetime
with app.app_context():
    db.create_all()

    app.security.datastore.find_or_create_role(name = "admin" , description = "SuperUSer of app")
    app.security.datastore.find_or_create_role(name = "user" , description = "General user of app")
    app.security.datastore.find_or_create_role(name = "doctor" , description = "doctor associated with app")


    db.session.commit()

    if not app.security.datastore.find_user(email = "user0@admin.com"):
        app.security.datastore.create_user(email = "user0@admin.com" ,username = "admin01", password = hash_password("1111"),
                                           roles = ['admin' ])
        
    if not app.security.datastore.find_user(email = "user1@user.com"):
        app.security.datastore.create_user(email = "user1@user.com" ,username = "user01", password = hash_password("1111"),
                                           roles = ['user' ])
    if not app.security.datastore.find_user(email = "user2@user.com"):
        app.security.datastore.create_user(email = "user2@user.com" ,username = "user02", password = hash_password("1111"),
                                           roles = ['doctor' ])
        
    # Create the precreated users data for their role respective table too
    """appoin = Appointment(patient_id = 1, # could be current_user.id 
                                doctor_id = 2,
                                date=date.today(),          # Python date object
                                time=datetime.now().time()
                                #status = "Booked",
                                #created_at = datetime.utcnow()
                                )
    db.session.add(appoin)"""
    db.session.commit()
# the following block previously created an Appointment with string values
    # for the date and time fields.  SQLite/SQLAlchemy requires actual Python
    # date/time objects for columns declared as db.Date/db.Time.  Trying to
    # insert "datehere"/"timehere" triggered the TypeError seen on startup.
    #
    # You can either remove the example appointment entirely or replace it
    # with valid data once you have real patient/doctor records.  For example:
    #
    # from datetime import date, datetime
    # appoin = Appointment(
    #     patient_id=1,               # integer PK of an existing Patient
    #     doctor_id=2,                # integer PK of an existing Doctor
    #     date=date.today(),          # Python date object
    #     time=datetime.now().time()  # Python time object
    # )
    # db.session.add(appoin)
    # db.session.commit()
    #
    # For now we simply omit the seed appointment to avoid the error.
    

 

if __name__ == "__main__":
    app.run()