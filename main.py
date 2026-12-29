from fastapi import FastAPI ,HTTPException ,Query , Depends , Request 
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from fastapi.exceptions import RequestValidationError
from schemas import ComplaintCreate , ComplaintUpdate, ComplaintStatusUpdate , UserRegister , UserLogin , LoginResponse , RegisterResponse , ComplaintCreateResponse , ComplaintResponse , ComplaintListResponse , ComplaintUpdateResponse , ComplaintDeleteResponse , AdminDeleteResponse , AdminStatusUpdateResponse
from typing import Annotated, Optional
from database import  get_db
from security import hash_password , create_access_token , verify_access_token ,verify_password
from fastapi.security import HTTPBearer , HTTPAuthorizationCredentials
import math
import logging

logging.basicConfig(
    filename="app.log",
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)

logger = logging.getLogger(__name__)
logger.info("Smart Complaint System started")


app = FastAPI(
  title = 'Welcome Complaint Management System',
  description = "Api for managing college and hostel complaints" )

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173"
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    logger.exception("Unhandled exception occurred")
    return JSONResponse(
        status_code=500,
        content={
            "success": False,
            "message": "Internal Server Error",
            "error_code": 500
        }
    )

@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, exc: RequestValidationError):


    logger.warning(
        "Validation Error on %s: %s",
        request.url.path,
        exc.errors()
    )

    return JSONResponse(
        status_code=422,
        content={
            "success": False,
            "message": "Validation Error",
            "error_code": 422,
            "details": exc.errors()
        }
    )

@app.exception_handler(HTTPException)
async def http_exception_handler(request: Request, exc: HTTPException):


    logger.warning(
        "HTTP Error %s on %s: %s",
        exc.status_code,
        request.url.path,
        exc.detail
    )

    return JSONResponse(
        status_code=exc.status_code,
        content={
            "success": False,
            "message": exc.detail,
            "error_code": exc.status_code
        }
    )


  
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

@app.post("/create/", response_model=ComplaintCreateResponse)
def create_complaint(complaint : ComplaintCreate, current_user: dict = Depends(get_current_user), db = Depends(get_db)):


  connection, cursor = db
  connection.start_transaction()

  try:

      # Get student ID from JWT
        user_id = int(current_user["sub"])

    # Find student's name from users table
        cursor.execute(
        "SELECT name FROM users WHERE id = %s",
        (user_id,)
      )
        user = cursor.fetchone()

        if user is None:
    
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
  

        complaint_id = cursor.lastrowid
        connection.commit()
  
        return {
             "message": "Complaint Created Successfully",
              "complaint_id": complaint_id

         }
  except Exception:
      connection.rollback()
      raise
     
  

@app.get("/viewcomplaints/{complaint_id}",response_model=ComplaintResponse)
def get_complaints(complaint_id:int,
current_user: dict = Depends(get_current_user), db = Depends(get_db)):

   connection , cursor = db
   user_id = int(current_user["sub"])

   query = "Select * from complaints where id = %s AND user_id = %s"
   cursor.execute(query,(complaint_id, user_id))

   result = cursor.fetchone()

  

  # for complaint in complaints :
  #   if complaint["id"] == complaint_id:
  #     return complaint

  
   if result is None:
     raise HTTPException(
      status_code= 404,
      detail = "Complaint not found"
    )

   return result 

@app.get("/mycomplaints", response_model=ComplaintListResponse)
def get_my_complaints(
    page: int = Query(1,ge=1),
    limit: int = Query(5,ge=1,le=100),
    current_user: dict = Depends(get_current_user),
    db=Depends(get_db)
):
    user_id = int(current_user["sub"])
    connection, cursor = db

    
   

    count_query = """
    SELECT COUNT(*) AS total
    FROM complaints
    WHERE user_id = %s
"""

    cursor.execute(count_query, (user_id,))
    total_records = cursor.fetchone()["total"]
    total_pages = math.ceil(total_records / limit)

    if total_records > 0 and page > total_pages:
         raise HTTPException(
            status_code=404,
            detail=f"Page not found. Total pages available: {total_pages}"
        )
    offset = (page -1) * limit
    query = "SELECT * FROM complaints WHERE user_id = %s order by id limit %s offset %s"
    cursor.execute(query,(user_id,limit, offset))
    result = cursor.fetchall()
    

    
    
    
    return {
            "page": page,
            "limit": limit,
            "total_records": total_records,
            "total_pages": total_pages,
            "complaints": result
        
    }
    
    
    





@app.get("/viewall",response_model=ComplaintListResponse)
def get_all_complaints(
    page: int =Query(1,ge=1),
    limit: int =Query(5,ge=1,le=100),
    current_user : dict = Depends(get_current_admin), db = Depends(get_db) ):

   _, cursor = db

   count_query = "Select count(*) as total from complaints"
   cursor.execute(count_query)
   total_records = cursor.fetchone()["total"]
   total_pages = math.ceil(total_records / limit)

   if total_records > 0 and page > total_pages:
    raise HTTPException(
        status_code=404,
        detail=f"Page not found. Total pages available: {total_pages}"
    )

   

   offset = (page -1) * limit

   query = "select * from complaints order by id Limit %s offset %s"
   cursor.execute(query,(limit, offset))

   result = cursor.fetchall()
   

   

   return {
    "page": page,
    "limit": limit,
    "total_records": total_records,
    "total_pages": total_pages,
    "complaints": result
}


@app.get("/viewcomplaintsCategory/",response_model=ComplaintListResponse)
def get_complaints(
    page: int = Query(1, ge=1),
    limit: int = Query(5, ge=1, le=100),
    category: Annotated[Optional[str], Query()] = None,
    status: Annotated[Optional[str], Query()] = None,
    current_user: dict = Depends(get_current_user),
    db=Depends(get_db)
):
    _, cursor = db

    offset = (page - 1) * limit

    # Build common filters
    conditions = " WHERE 1=1"
    values = []

    if current_user["role"] == "student":
        conditions += " AND user_id = %s"
        values.append(int(current_user["sub"]))

    if category:
        conditions += " AND LOWER(category) = LOWER(%s)"
        values.append(category)

    if status:
        conditions += " AND LOWER(status) = LOWER(%s)"
        values.append(status)

    # Count total matching complaints
    count_query = "SELECT COUNT(*) AS total FROM complaints" + conditions

    cursor.execute(count_query, tuple(values))
    total_records = cursor.fetchone()["total"]

    # Calculate total pages
    total_pages = math.ceil(total_records / limit)

    # Validate requested page
    if total_records > 0 and page > total_pages:
     raise HTTPException(
        status_code=404,
        detail=f"Page not found. Total pages available: {total_pages}"
    )


    # Fetch paginated complaints
    query = "SELECT * FROM complaints" + conditions
    query += " ORDER BY id LIMIT %s OFFSET %s"

    pagination_values = values.copy()
    pagination_values.extend([limit, offset])

    cursor.execute(query, tuple(pagination_values))
    result = cursor.fetchall()

    return {
        "page": page,
        "limit": limit,
        "total_records": total_records,
        "total_pages": total_pages,
        "complaints": result
    }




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

@app.put("/editcpmplaints/{complaint_id}", response_model=ComplaintUpdateResponse)
def update_complaint(complaint_id: int, data: ComplaintUpdate,  current_user: dict = Depends(get_current_user), db = Depends(get_db)):
   
   user_id = int(current_user["sub"])
   connection, cursor = db

   connection.start_transaction()
   try:
       query = "select status from complaints where id = %s AND user_id = %s"
       cursor.execute(query,(complaint_id,user_id))

       result = cursor.fetchone()

       if result is None:
    
          raise HTTPException(
           status_code= 404, detail = "Complaint not found"
         )

       if result['status'] != "Pending":
       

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

   

       return {
        "message": "Complaint Updated Successfully"
       }
   except Exception:
     connection.rollback()
     raise 
      
       
   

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

@app.put("/complaints/{complaint_id}/status", response_model=AdminStatusUpdateResponse)
def update_status(complaint_id : int, data: ComplaintStatusUpdate, current_user: dict = Depends(get_current_admin), db = Depends(get_db)):

   connection, cursor = db
   connection.start_transaction()

   try:

       query = "select * from complaints where id = %s"
       cursor.execute(query,(complaint_id,))

       result = cursor.fetchone()

       if result is None:
     
          raise HTTPException(
             status_code=404,
             detail="Complaint Not Found"
         )

       query = "Update complaints set status = %s where id = %s"
       values = (data.status,
             complaint_id)

       cursor.execute(query,values)
       connection.commit()

   

       return {
          "message": "Status Updated Successfully",
          "complaint_id": complaint_id,
           "status": data.status
       }
   except Exception:
       connection.rollback()
       raise
   


          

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
    

@app.delete("/student/complaints/{complaint_id}",response_model=ComplaintDeleteResponse)
def student_delete_complaint(complaint_id: int, current_user: dict = Depends(get_current_user), db = Depends(get_db)):

    user_id = int(current_user["sub"])

    connection, cursor = db

    connection.start_transaction()

    try:

    # Check complaint ownership
          query = """
               SELECT * FROM complaints
               WHERE id = %s AND user_id = %s
             """
          cursor.execute(query, (complaint_id, user_id))

          result = cursor.fetchone()

          if result is None:
        
              raise HTTPException(
                status_code=404,
               detail="Complaint not found"
          )

    # Check complaint status
          if result["status"] != "Pending":
       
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

   

          return {
                 "message": "Your complaint deleted successfully",
                "complaint_id": complaint_id
             }
    except Exception:
         connection.rollback()
         raise

@app.delete("/admin/complaints/{complaint_id}", response_model=AdminDeleteResponse)
def admin_delete_complaint(complaint_id: int ,     current_user: dict = Depends(get_current_admin), db = Depends(get_db)):


    connection, cursor = db
    connection.start_transaction()

    
    try:
    # Check complaint exists
        query = "SELECT * FROM complaints WHERE id = %s"
        cursor.execute(query, (complaint_id,))

        result = cursor.fetchone()

        if result is None:
        
          raise HTTPException(
            status_code=404,
            detail="Complaint not found"
        )

    # Delete complaint
        query = "DELETE FROM complaints WHERE id = %s"
        cursor.execute(query, (complaint_id,))

        connection.commit()

    

        return {
          "message": "Complaint deleted successfully by Admin",
           "complaint_id": complaint_id
        }
    except Exception:
        connection.rollback()
        raise

# from security import hash_password, verify_password

# hashed = hash_password("rahul1234")

# print(hashed)
# print(verify_password("rahul1234", hashed))
# print(verify_password("wrong1234", hashed))


#Registration end point

@app.post("/register/", response_model=RegisterResponse)
def register_student(user: UserRegister, db = Depends(get_db)):

    connection, cursor = db
    connection.start_transaction()


    try:

    # Check whether email already exists
       query = "SELECT * FROM users WHERE email = %s"
       cursor.execute(query, (user.email,))
       result = cursor.fetchone()

       if result:
        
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

    

       return {
        "message": "Student registered successfully",
        "user_id": user_id
      }


    except Exception:
     connection.rollback()
     raise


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


@app.post("/login/", response_model=LoginResponse)
def login_user(user: UserLogin, db = Depends(get_db)):

    connection, cursor = db

    query = "SELECT * FROM users WHERE email = %s"
    cursor.execute(query, (user.email,))
    result = cursor.fetchone()

    if result is None:
        
        raise HTTPException(
            status_code=401,
            detail="Invalid email or password"
        )

    if not verify_password(user.password, result["password_hash"]):
        
        raise HTTPException(
            status_code=401,
            detail="Invalid email or password"
        )

    token = create_access_token(
        user_id=result["id"],
        role=result["role"]
    )

    

    return {
        "message": "Login successful",
        "access_token": token,
        "token_type": "bearer",
        "role": result["role"]
    }


# Admin View Single Complaint

@app.get("/admin/complaints/{complaint_id}", response_model=ComplaintResponse)
def admin_view_complaint(
    complaint_id: int,
    current_user: dict = Depends(get_current_admin),
    db = Depends(get_db)
):
    connection, cursor = db

    query = "SELECT * FROM complaints WHERE id = %s"
    cursor.execute(query, (complaint_id,))

    result = cursor.fetchone()

    if result is None:
        raise HTTPException(
            status_code=404,
            detail="Complaint not found"
        )

    return result



@app.get("/admin/dashboard-stats/")
def get_dashboard_stats(
    current_user: dict = Depends(get_current_admin),
    db=Depends(get_db)
):
    connection, cursor = db

    query = """
        SELECT
            COUNT(*) AS total,
            COALESCE(SUM(status = 'Pending'), 0) AS pending,
            COALESCE(SUM(status = 'In Progress'), 0) AS in_progress,
            COALESCE(SUM(status = 'Resolved'), 0) AS resolved
        FROM complaints
    """

    cursor.execute(query)
    result = cursor.fetchone()

    return {
        "total": result["total"],
        "pending": result["pending"],
        "in_progress": result["in_progress"],
        "resolved": result["resolved"]
    }
      
                            
                          

   




