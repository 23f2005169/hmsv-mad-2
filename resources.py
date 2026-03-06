from flask_restful import Api , Resource , reqparse

from application.models import *
from flask_security import auth_required , roles_required , roles_accepted , current_user

api = Api()

"""def roles_list(roles):
    role_names = []
    for role in roles:
        role_names.append(role.name)
    return role_names

parser = reqparse.RequestParser()
parser.add_argument("patient_id")
parser.add_argument("doctor_id")
parser.add_argument("date")
parser.add_argument("time")
#parser.add_argument("status")my
#parser.add_argument("created_at")


class appoinApi(Resource):
    @auth_required('token')
    @roles_accepted('admin' , 'user')
    def get(self):
        appointments = []
        appoint_json = []
        if "admin" in roles_list(current_user.roles):
            appointments = Appointment.query.all()
        else:
            # Get appointments for current user's patient profile
            if current_user.patient_profile:
                appointments = current_user.patient_profile.appointments
            else:
                appointments = []
                    
        for a in appointments:
            appoint_json.append({
                "id": a.id,
                "Patient_id": a.Patient_id,
                "doctor_id": a.doctor_id,
                "date": a.date,
                "time": a.time,
                "status": a.status,
                "created_at": a.created_at
            })
        if appoint_json:
            return appoint_json, 200
        return {
            "message": "No appointments found"
        }, 404
    @auth_required('token')
    @roles_accepted( 'user')
    def post(self):
        args = parser.parse_args()
        try:
            appoin = Appointment(patient_id = args["patient_id"], # could be current_user.id 
                                doctor_id = args["doctor_id"],
                                date = args["date"],
                                time = args["time"],
                                #status = "Booked",
                                #created_at = datetime.utcnow()
                                )
            db.session.add(appoin)
            db.session.commit()
            return{
                "message" : "appointment created successfully",
                
            }
        except :
            return{
                "message" : "One or more required fields are missing"
            },400
        
    @auth_required('token')
    @roles_accepted('user')
    def put(self , id):
        args = parser.parse_args()
        apoin = Appointment.query.get(id)
        apoin.date = args["date"]
        apoin.time = args["time"]
        db.session.commit()
        return{
            "message" : "appointment updated successfully"
        }
        
    @auth_required('token')
    @roles_accepted('admin' , 'user' , 'doctor')    
    def delete(self , id):
        apoin = Appointment.query.get(id)
        if not apoin:
            return{
                "message" : "appointment not found"
            },404
        apoin.status = "Cancelled"
        db.session.commit()
        return{
            "message" : "appointment deleted successfully"
        }

api.add_resource(appoinApi , '/api/get_appointments',"/api/create_appointment" , "/api/update_appointment/<int:id>" , "/api/delete_appointment/<int:id>")


class PatientProfileApi(Resource):
    @auth_required('token')
    @roles_accepted('user')
    def get(self):
        patient_profile = current_user.patient_profile
        if not patient_profile:
            return {
                "message": "Patient profile not found"
            }, 404
        return {
            "id": patient_profile.id,
            "user_id": patient_profile.user_id,
            "name": patient_profile.name,
            "age": patient_profile.age,
            "gender": patient_profile.gender,
            "phone_number": patient_profile.phone_number
        }, 200
    
    @auth_required('token')
    @roles_accepted('user') 
    def post(self):
        patient_profile = current_user.patient_profile
        if not patient_profile:
            return {
                "message": "Patient profile not found"
            }, 404
        return {
            "id": patient_profile.id,
            "user_id": patient_profile.user_id,
            "name": patient_profile.name,
            "age": patient_profile.age,
            "gender": patient_profile.gender,
            "phone_number": patient_profile.phone_number
        }, 200
    @auth_required('token')
    @roles_accepted('user')
    def put(self):
        patient_profile = current_user.patient_profile
        if not patient_profile:
            return {
                "message": "Patient profile not found"
            }, 404
        return {
            "id": patient_profile.id,
            "user_id": patient_profile.user_id,
            "name": patient_profile.name,
            "age": patient_profile.age,
            "gender": patient_profile.gender,
            "phone_number": patient_profile.phone_number
        }, 200
    @auth_required('token')
    @roles_accepted('user') 
    def delete(self):
        pass"""