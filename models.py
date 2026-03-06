from .database import db
from flask_security import UserMixin , RoleMixin
from datetime import datetime

class User(db.Model , UserMixin):
    id = db.Column(db.Integer , primary_key = True)
    email = db.Column(db.String(255) , unique = True , nullable = False)
    username = db.Column(db.String(255) , nullable = False)
    password = db.Column(db.String(255) , nullable = False)
    fs_uniquifier = db.Column(db.String , unique = True , nullable = False) #it helps in seeing if the user is admin or user and where should that person is given access to 
    active = db.Column(db.Boolean , nullable = False )
    roles = db.relationship("Role" ,backref = "bearer" , secondary = "user_roles")

class Role(db.Model,RoleMixin):
    id = db.Column(db.Integer , primary_key = True)
    name = db.Column(db.String(255) , unique = True , nullable = False)
    description = db.Column(db.String )

class UserRoles(db.Model):
    id = db.Column(db.Integer , primary_key = True)
    user_id = db.Column(db.Integer , db.ForeignKey('user.id'))
    role_id = db.Column(db.Integer , db.ForeignKey("role.id"))

class Patient(db.Model):
    id = db.Column(db.Integer , primary_key = True)
    user_id = db.Column(db.Integer, db.ForeignKey("user.id"), nullable=False)
    age = db.Column(db.Integer)
    gender = db.Column(db.String)
    blood_group = db.Column(db.String)
    user = db.relationship("User", backref="patient_profile")

class Doctor(db.Model):
    id = db.Column(db.Integer , primary_key = True)
    user_id = db.Column(db.Integer, db.ForeignKey("user.id"), nullable=False)
    department_id = db.Column(db.Integer , db.ForeignKey("department.id"))
    availability = db.Column(db.Text)  # JSON string for 7-day slots
    is_blacklisted = db.Column(db.Boolean, default=False)
    user = db.relationship("User", backref="doctor_profile")
    department = db.relationship("Department", backref="doctors")

class Department(db.Model):
   id = db.Column(db.Integer , primary_key = True)
   name  = db.Column(db.String, unique=True , nullable = False)
   description = db.Column(db.String)
# would be Booked if doc is available , doc can cancel it or patient can cancel it , patient could reshedule it , not doc . doc would mark completed r cancelled appointment 
class Appointment(db.Model):
    id = db.Column(db.Integer , primary_key = True)
    patient_id =  db.Column(db.Integer , db.ForeignKey("patient.id"), nullable =False )
    doctor_id = db.Column(db.Integer, db.ForeignKey("doctor.id"),nullable = False)
    date = db.Column(db.Date , nullable = False)
    time = db.Column(db.Time,nullable = False)
    status = db.Column(db.String,default="Requested")
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    patient = db.relationship("Patient", backref="appointments")
    doctor = db.relationship("Doctor", backref="appointments")

class Treatment(db.Model):
    id = db.Column(db.Integer,primary_key = True)
    appointment_id = db.Column(db.Integer,db.ForeignKey("appointment.id"),unique = True , nullable=False)
    visit_type = db.Column(db.String)
    tests_done = db.Column(db.String)
    diagnosis = db.Column(db.String(255))  # was used TExt in gpt , cuould see and solve that 
    prescription = db.Column(db.String(255))
    medicines = db.Column(db.String(255))
    notes = db.Column(db.String(255))
    appointment = db.relationship("Appointment", backref="treatment")
