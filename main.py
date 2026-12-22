from fastapi import FastAPI ,HTTPException ,Query , Depends
from schemas import ComplaintCreate , ComplaintUpdate, ComplaintStatusUpdate , UserRegister , UserLogin
from typing import Annotated, Optional
from database import get_db_connection
from security import hash_password , create_access_token , verify_access_token ,verify_password
from fastapi.security import HTTPBearer , HTTPAuthorizationCredentials


app = FastAPI(
  title = 'Welcome Complaint Management System',
  description = "Api for managing college and hostel complaints" )
 
  
#Temporary Storage
complaints = []

@app.get("/")
def home():
  return {
    "message": "Welcome to Smart Complaint Managemnt System"
  }

bearer_scheme = HTTPBearer(auto_error=False)


def get_current_user(
    credentials: Optional[HTTPAuthorizationCredentials] = Depends(bearer_scheme)
):
    if credentials is None:
        raise HTTPException(
            status_code=401,
            detail="Token is missing"
        )

    token = credentials.credentials

    payload = verify_access_token(token)

    if payload is None:
        raise HTTPException(
            status_code=401,
            detail="Invalid or expired token"
        )

    return payload

def get_current_admin(
    current_user: dict = Depends(get_current_user)
):
    if current_user["role"] != "admin":
        raise HTTPException(
            status_code=403,
            detail="Only admin can access this resource"
        )

    return current_user

@app.post("/create/")
def create_complaint(complaint : ComplaintCreate, current_user: dict = Depends(get_current_user)):


  connection = get_db_connection()
  cursor = connection.cursor(dictionary=True)

      # Get student ID from JWT
  user_id = int(current_user["sub"])

    # Find student's name from users table
  cursor.execute(
        "SELECT name FROM users WHERE id = %s",
        (user_id,)
    )
  user = cursor.fetchone()

  if user is None:
        cursor.close()
        connection.close()
        raise HTTPException(status_code=404, detail="User not found")


  query = """
     Insert Into complaints
     ( student_name,user_id,title, description, category) 
     Values(%s, %s, %s, %s, %s) 

   """

  values = (
     user["name"],
     user_id,
     complaint.title,
     complaint.description,
     complaint.category
     
  )

  cursor.execute(query, values)
  connection.commit()

  complaint_id = cursor.lastrowid

  cursor.close()
  connection.close()

  return {
     "message": "Complaint Created Successfully",
     "complaint_id": complaint_id

  }
     
  

@app.get("/viewcomplaints/{complaint_id}")
def get_complaints(complaint_id:int,
current_user: dict = Depends(get_current_user)):

   connection = get_db_connection()

   cursor = connection.cursor(dictionary=True)
   user_id = int(current_user["sub"])

   query = "Select * from complaints where id = %s AND user_id = %s"
   cursor.execute(query,(complaint_id, user_id))

   result = cursor.fetchone()

   cursor.close()
   connection.close()

  # for complaint in complaints :
  #   if complaint["id"] == complaint_id:
  #     return complaint

  
   if result is None:
     raise HTTPException(
      status_code= 404,
      detail = "Complaint not found"
    )

   return result 

@app.get("/mycomplaints")
def get_my_complaints(current_user: dict = Depends(get_current_user)):

    user_id = int(current_user["sub"])

    connection = get_db_connection()
    cursor = connection.cursor(dictionary=True)

    query = "SELECT * FROM complaints WHERE user_id = %s"
    cursor.execute(query,(user_id,))
    result = cursor.fetchall()
    cursor.close()
    connection.close()
    
    return result





@app.get("/viewall")
def get_all_complaints(current_user : dict = Depends(get_current_admin)):

   connection = get_db_connection()
   cursor = connection.cursor(dictionary = True)

   query = "select * from complaints"
   cursor.execute(query)

   result = cursor.fetchall()

   cursor.close()
   connection.close()

   return result

@app.get("/viewcomplaintsCategory/")
def get_complaints(
    category: Annotated[Optional[str], Query()] = None,
    status: Annotated[Optional[str], Query()] = None,
     current_user: dict = Depends(get_current_user)
):
    connection = get_db_connection()
    cursor = connection.cursor(dictionary=True)

    query = "SELECT * FROM complaints WHERE 1=1"
    values = []

    if current_user["role"] == "student":
       query += " AND user_id = %s"
       values.append(int(current_user["sub"]))

    if category:
        query += " AND LOWER(category) = LOWER(%s)"
        values.append(category)

    if status:
        query += " AND LOWER(status) = LOWER(%s)"
        values.append(status)

    cursor.execute(query, tuple(values))

    result = cursor.fetchall()

    cursor.close()
    connection.close()

    return result



# @app.delete("/removecomplaints/{complaint_id}")
# def delete_complaint(complaint_id: int):

#      connection = get_db_connection()
#      cursor = connection.cursor(dictionary = True)

#      query = "Select * from complaints where id = %s"
#      cursor.execute(query,(complaint_id,))

#      result = cursor.fetchone()

#      if result is None:
#             cursor.close()
#             connection.close()
#             raise HTTPException(
#                 status_code= 404, detail = "Complaint not found"
#             )

#      query = "Delete from complaints where id = %s"
#      cursor.execute(query,(complaint_id,))

#      connection.commit()

#      cursor.close()
#      connection.close()

#      return {
#          "message": "complaint deleted successfully"
#      }



  #  for complaint in complaints:
  #     if complaint['id'] == complaint_id:
  #         complaints.remove(complaint)

  #         return {
  #           "message": "Complaint deleted Successfully"  
  #         }


  #  raise HTTPException(
  #      status_code= 404, detail = "Complaint not found"
  #   )

@app.put("/editcpmplaints/{complaint_id}")
def update_complaint(complaint_id: int, data: ComplaintUpdate,  current_user: dict = Depends(get_current_user)):
   
   user_id = int(current_user["sub"])
   connection = get_db_connection()
   cursor = connection.cursor(dictionary = True)

   query = "select status from complaints where id = %s AND user_id = %s"
   cursor.execute(query,(complaint_id,user_id))

   result = cursor.fetchone()

   if result is None:
       cursor.close()
       connection.close()
       raise HTTPException(
           status_code= 404, detail = "Complaint not found"
       )

   if result['status'] != "Pending":
       cursor.close()
       connection.close()

       raise HTTPException(
                  status_code= 400, detail = "Only Pending Complaint can be edited"
              )

   query = """
          Update Complaints set title = %s, description = %s, category = %s 
          where id = %s AND
          user_id = %s
       """

   values = (
      data.title,
      data.description,
      data.category,
      complaint_id,
      user_id
   )

   cursor.execute(query, values)
   connection.commit()

   cursor.close()
   connection.close()

   return {
        "message": "Complaint Updated Successfully"
    }
       
   

  #  for complaint in complaints:
  #     if complaint["id"] == complaint_id:

  #        if complaint["status"] != "Pending":
  #           raise HTTPException(
  #              status_code=400,
  #              detail = "Only Pending Complaint can be edited"
  #           )

         
         
  #        complaint["title"] = data.title
  #        complaint["description"] = data.description
  #        complaint["category"] = data.category

  #        return {
  #           "message": "Complaint Update Successfully",
  #           "complaint": complaint
  #        }
  #  raise HTTPException(status_code= 404, detail= "Complaint Not  Found")

@app.put("/complaints/{complaint_id}/status")
def update_status(complaint_id : int, data: ComplaintStatusUpdate, current_user: dict = Depends(get_current_admin)):

   connection = get_db_connection()
   cursor = connection.cursor(dictionary = True)

   query = "select * from complaints where id = %s"
   cursor.execute(query,(complaint_id,))

   result = cursor.fetchone()

   if result is None:
      cursor.close()
      connection.close()
      raise HTTPException(
            status_code=404,
            detail="Complaint Not Found"
        )

   query = "Update complaints set status = %s where id = %s"
   values = (data.status,
             complaint_id)

   cursor.execute(query,values)
   connection.commit()

   cursor.close()
   connection.close()

   return {
        "message": "Status Updated Successfully",
        "complaint_id": complaint_id,
        "status": data.status
    }


          

  #  for complaint in complaints:
  #      if complaint["id"] == complaint_id:
  #         complaint["status"] = data.status

  #         return{
  #            "message": "Status Update Successfully",
  #            "complaint" : complaint
  #         }
  #  raise  HTTPException(
  #     status_code= 404, 
  #     detail = "Complaint Not Found"
  #  )  
    

@app.delete("/student/complaints/{complaint_id}")
def student_delete_complaint(complaint_id: int, current_user: dict = Depends(get_current_user)):

    user_id = int(current_user["sub"])

    connection = get_db_connection()
    cursor = connection.cursor(dictionary=True)

    # Check complaint ownership
    query = """
        SELECT * FROM complaints
        WHERE id = %s AND user_id = %s
    """
    cursor.execute(query, (complaint_id, user_id))

    result = cursor.fetchone()

    if result is None:
        cursor.close()
        connection.close()
        raise HTTPException(
            status_code=404,
            detail="Complaint not found"
        )

    # Check complaint status
    if result["status"] != "Pending":
        cursor.close()
        connection.close()
        raise HTTPException(
            status_code=400,
            detail="Only Pending complaints can be deleted"
        )

    # Delete complaint
    query = """
        DELETE FROM complaints
        WHERE id = %s AND user_id = %s
    """
    cursor.execute(query, (complaint_id, user_id))

    connection.commit()

    cursor.close()
    connection.close()

    return {
        "message": "Your complaint deleted successfully"
    }


@app.delete("/admin/complaints/{complaint_id}")
def admin_delete_complaint(complaint_id: int ,     current_user: dict = Depends(get_current_admin)):

    connection = get_db_connection()
    cursor = connection.cursor(dictionary=True)

    # Check complaint exists
    query = "SELECT * FROM complaints WHERE id = %s"
    cursor.execute(query, (complaint_id,))

    result = cursor.fetchone()

    if result is None:
        cursor.close()
        connection.close()
        raise HTTPException(
            status_code=404,
            detail="Complaint not found"
        )

    # Delete complaint
    query = "DELETE FROM complaints WHERE id = %s"
    cursor.execute(query, (complaint_id,))

    connection.commit()

    cursor.close()
    connection.close()

    return {
        "message": "Complaint deleted successfully by Admin",
        "complaint_id": complaint_id
    }

# from security import hash_password, verify_password

# hashed = hash_password("rahul1234")

# print(hashed)
# print(verify_password("rahul1234", hashed))
# print(verify_password("wrong1234", hashed))


#Registration end point

@app.post("/register/")
def register_student(user: UserRegister):

    connection = get_db_connection()
    cursor = connection.cursor(dictionary=True)

    # Check whether email already exists
    query = "SELECT * FROM users WHERE email = %s"
    cursor.execute(query, (user.email,))
    result = cursor.fetchone()

    if result:
        cursor.close()
        connection.close()
        raise HTTPException(
            status_code=400,
            detail="Email already registered"
        )

    # Hash password
    hashed_password = hash_password(user.password)

    # Insert student
    query = """
        INSERT INTO users (name, email, password_hash, role)
        VALUES (%s, %s, %s, %s)
    """

    values = (
        user.name,
        user.email,
        hashed_password,
        "student"
    )

    cursor.execute(query, values)
    connection.commit()

    user_id = cursor.lastrowid

    cursor.close()
    connection.close()

    return {
        "message": "Student registered successfully",
        "user_id": user_id
    }


token = create_access_token(1, "student")

print(token)



token = create_access_token(1, "student")

print("Generated Token:", token)

decoded_data = verify_access_token(token)

print("Decoded Data:", decoded_data)





@app.get("/test-auth/")
def test_auth(
    current_user: dict = Depends(get_current_user)
):
    return {
        "message": "Authentication successful",
        "user": current_user
    }


@app.post("/login/")
def login_user(user: UserLogin):

    connection = get_db_connection()
    cursor = connection.cursor(dictionary=True)

    query = "SELECT * FROM users WHERE email = %s"
    cursor.execute(query, (user.email,))
    result = cursor.fetchone()

    if result is None:
        cursor.close()
        connection.close()
        raise HTTPException(
            status_code=401,
            detail="Invalid email or password"
        )

    if not verify_password(user.password, result["password_hash"]):
        cursor.close()
        connection.close()
        raise HTTPException(
            status_code=401,
            detail="Invalid email or password"
        )

    token = create_access_token(
        user_id=result["id"],
        role=result["role"]
    )

    cursor.close()
    connection.close()

    return {
        "message": "Login successful",
        "access_token": token,
        "token_type": "bearer"
    }

       
      
                            
                          

   




