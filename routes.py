from application.database import db
from application.models import *
from app import app
from flask import jsonify , request
from flask_security import hash_password ,auth_required , roles_required, current_user , roles_accepted
from werkzeug.security import check_password_hash , generate_password_hash
from flask import render_template 
from flask_security import verify_password
from flask_login import login_user
from datetime import datetime

def roles_list(roles):
    role_names = []
    for role in roles:
        role_names.append(role.name)
    return role_names

@app.route('/' , methods = ["GET"])
def home():
    return render_template("index.html")

@app.route('/api/login', methods=["POST"])
def user_login():
    body = request.get_json()
    email = body["email"]
    password = body["password"]

    if not email:
        return jsonify({
            "message": "Emial is required!"
        })  , 400
    user = app.security.datastore.find_user(email = email)

    if user:
        if verify_password(password , user.password):
            login_user(user)
            token = user.get_auth_token()

            return jsonify({
    "message": "Login successful",
    "user_id": user.id,
    "email": user.email,
    "username": user.username,
    "roles": roles_list(user.roles),
    "token": token
}), 200

    return jsonify({"message": "Invalid credentials"}), 401
#------------------PATIENT--------DASHBOARD----------------------------------------------------------------------------#

@app.route('/api/user_dashboard' , methods = ["GET"])
@auth_required('token')
@roles_accepted('user','admin')
def user_home():
    user = current_user


    return jsonify({
        "username":user.username,
        "email":user.email,
        "roles" : roles_list(user.roles)
    })

# --- READ: Get Patient Appointments ---
@app.route('/api/patient/appointments', methods=['GET'])
@auth_required('token')
@roles_accepted('user', 'admin', 'doctor')
def get_appointments():
    # 1. Fetch appointments based on Role
    if current_user.has_role('admin'):
        appointments = Appointment.query.all()
    elif current_user.has_role('doctor'):
        # Get doctor profile from backref list
        doctor = current_user.doctor_profile[0]
        appointments = Appointment.query.filter_by(doctor_id=doctor.id).all()
    else:
        # Normal patient user
        if not current_user.patient_profile:
            return jsonify({"message": "no patient profile found"}), 404
        appointments = current_user.patient_profile[0].appointments

    # 2. Check if the list is empty
    if not appointments:
        return jsonify({"message": "no appointments to show"}), 404

    # 3. Serialize data if appointments exist
    result = []
    for appt in appointments:
        result.append({
            "id": appt.id,
            "patient_name": appt.patient.user.username,
            "doctor_name": appt.doctor_id,
            "date": appt.date.isoformat(),
            "time": appt.time.strftime("%H:%M"),
            "status": appt.status,
            "created_at": appt.created_at.isoformat()
        })

    return jsonify(result), 200
# --- CREATE: Book Appointment ---
from datetime import datetime

@app.route('/api/create_appointment', methods=['POST'])
@auth_required('token')
@roles_accepted('user')
def create_appointment():
    data = request.get_json()
    
    # Get the patient profile for the current logged-in user
    patient = current_user.patient_profile[0]
    
    try:
        # Convert incoming strings "YYYY-MM-DD" and "HH:MM" to Python objects
        # required by your Appointment model
        date_obj = datetime.strptime(data['date'], '%Y-%m-%d').date()
        time_obj = datetime.strptime(data['time'], '%H:%M').time()
        
        # Check for doctor conflict (Same doctor, date, and time)
        exists = Appointment.query.filter_by(
            doctor_id=data['doctor_id'],
            date=date_obj,
            time=time_obj
        ).first()
        
        if exists:
            return jsonify({"message": "Doctor is already booked for this time"}), 400

        new_appt = Appointment(
            patient_id=patient.id,
            doctor_id=data['doctor_id'],
            date=date_obj,
            time=time_obj,
            status="Booked"
        )
        
        db.session.add(new_appt)
        db.session.commit()
        
        return jsonify({"message": "Appointment created successfully", "id": new_appt.id}), 201
        
    except (KeyError, ValueError) as e:
        return jsonify({"message": "Invalid data format. Use YYYY-MM-DD and HH:MM"}), 400
# --- UPDATE: Reschedule Appointment ---
@app.route('/api/patient/update_appointment/<int:id>', methods=['PUT'])
@auth_required('token')
@roles_accepted('user')
def update_appointment(id):
    data = request.get_json()
    appt = Appointment.query.get_or_404(id)
    
    # Ensure the user owns this appointment
    if appt.patient_id != current_user.patient_profile[0].id:
        return jsonify({"message": "Unauthorized"}), 403

    appt.date = datetime.strptime(data['date'], '%Y-%m-%d').date()
    appt.time = datetime.strptime(data['time'], '%H:%M').time()
    db.session.commit()
    return jsonify({"message": "Appointment rescheduled successfully"}), 200

# --- DELETE: Cancel Appointment ---
@app.route('/api/patient/cancel_appointment/<int:id>', methods=['DELETE'])
@auth_required('token')
@roles_accepted('user')
def cancel_appointment(id):
    appt = Appointment.query.get_or_404(id)
    
    # Check ownership
    if appt.patient_id != current_user.patient_profile[0].id:
        return jsonify({"message": "Unauthorized"}), 403

    # Per the wireframe/requirements, we usually mark as "Cancelled" instead of hard deleting
    appt.status = "Cancelled"
    db.session.commit()
    return jsonify({"message": "Appointment cancelled"}), 200
#------------------------------R_E_G_I_S_T_E_R_A_T_I)_ON--------------------------#
@app.route('/api/register' , methods = ["POST"])
def create_user():
    credentials = request.get_json()
    if not app.security.datastore.find_user(email =credentials["email"] ):
        app.security.datastore.create_user(email = credentials["email"] ,username =credentials["username"], password = hash_password(credentials["password"]),
                                           roles = ['user'])
        db.session.commit()
        
        user_active = app.security.datastore.find_user(email =credentials["email"] )
        blood_group = credentials.get("blood_group")
        gender = credentials.get("gender")
        age  = credentials.get("age")
            
        patient = Patient( user_id = user_active.id , blood_group = blood_group , age = age , gender = gender)
        db.session.add(patient)
        db.session.commit()

        return jsonify({
                "message" : "patient details filled successfully"
            }),200
        
    return jsonify({
        "message" : "data missing"
    }),404

#-------------------------DEPARTMENTS---------------------
@app.route("/api/patient/departments", methods=["GET"])
@auth_required('token')
@roles_required('user')
def show_departments():

    departments = Department.query.all()

    
    dept_list = []

    for dept in departments:
                dept_list.append({
                    "id": dept.id,
                    "name": dept.name,
                    "description": dept.description
                })

    return jsonify(dept_list), 200
#------------------------------DOCTOR_DASHBOARD_______________________0-------------------------------------------------#   
@app.route('/api/doctor/<int:ap_id>' , methods = ["POST"])
@auth_required('token')
@roles_accepted('doctor')   # or roles_required ?

def completed(ap_id):
    body = request.get_json()   
    appoint = Appointment.query.get(ap_id)
    if not appoint:
        return jsonify({
            "message" : "appointment not found"
        }),404
    appoint.status = body["status"]
    db.session.commit()
    return jsonify({
        "message" : "appointment status updated successfully"
    })



#--------------------ADMIN DASHBOARD---------------------------------------------
@app.route("/api/patients", methods=["GET"])
@auth_required('token')
@roles_required('admin')
def show_patients():

    patients = Patient.query.all()

    
    pate_list = []

    for p in patients:
                pate_list.append({
                    "id": p.id,
                    "name": p.user.username,
                    "description": p.age,

                })

    return jsonify(pate_list), 200

@app.route("/api/doctors", methods=["GET"])
@auth_required('token')
@roles_required('admin')
def show_doctors():

    docs = Doctor.query.all()

    
    doc_list = []

    for p in docs:
                doc_list.append({
                    "id": p.id,
                    "name": p.user.username,
                    "department": p.department.name,
                })

    return jsonify(doc_list), 200
