from fastapi import FastAPI, Depends
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from app.api.v1 import auth, uploads, matches, journal

app = FastAPI(
    title="Receipts to Ledger API",
    description="API for uploading CSVs, running matching, previewing journals, and authentication.",
    version="1.0.0",
)

bearer_scheme = HTTPBearer()


def get_current_user(token: HTTPAuthorizationCredentials = Depends(bearer_scheme)):
    return token.credentials


# Root endpoint
@app.get("/", tags=["root"])
def root():
    return {"message": "Welcome to Receipts to Ledger API"}


# Example route using Bearer token authentication
@app.get("/test-auth", tags=["auth"])
def test_auth(token: HTTPAuthorizationCredentials = Depends(get_current_user)):
    """
    Test authentication by requiring a Bearer token.
    """
    return {"message": "You're authenticated!", "token": token}


# Include versioned routers and apply authentication globally
app.include_router(auth.router, prefix="/api/v1/auth", tags=["auth"])
app.include_router(uploads.router, prefix="/api/v1/uploads", tags=["uploads"], dependencies=[Depends(get_current_user)])
app.include_router(matches.router, prefix="/api/v1/matches", tags=["matches"], dependencies=[Depends(get_current_user)])
app.include_router(journal.router, prefix="/api/v1/journal", tags=["journal"], dependencies=[Depends(get_current_user)])

# from fastapi import FastAPI, Depends
# from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
# from fastapi.middleware.cors import CORSMiddleware  # Import CORSMiddleware
# from app.api.v1 import auth, uploads, matches, journal
#
# # Create FastAPI app with metadata
# app = FastAPI(
#     title="Receipts to Ledger API",
#     description="API for uploading CSVs, running matching, previewing journals, and authentication.",
#     version="1.0.0",
# )
#
# # ✅ Use HTTPBearer for handling Bearer tokens
# bearer_scheme = HTTPBearer()
#
# # CORS configuration: Allow specific origins (frontend URLs)
# origins = [
#     "http://localhost:3000",  # Add the URL of your frontend
#     "http://127.0.0.1:3000",  # In case you're using 127.0.0.1 as the frontend URL
# ]
#
# # Add CORSMiddleware to allow cross-origin requests
# app.add_middleware(
#     CORSMiddleware,
#     allow_origins=origins,  # Allows specific origins
#     allow_credentials=True,
#     allow_methods=["*"],  # Allows all HTTP methods (GET, POST, PUT, DELETE, etc.)
#     allow_headers=["*"],  # Allows all headers
# )
#
#
# # 🔐 Function to extract and validate JWT token (global)
# def get_current_user(token: HTTPAuthorizationCredentials = Depends(bearer_scheme)):
#     # Here you can decode and verify the JWT token and extract user information
#     # You could implement JWT verification logic here
#     # For now, we'll assume the token is valid and proceed
#
#     if not token.credentials:
#         raise HTTPException(status_code=401, detail="Invalid token")
#
#     return token.credentials  # This will return the raw Bearer token
#
#
# # Root endpoint
# @app.get("/", tags=["root"])
# def root():
#     return {"message": "Welcome to Receipts to Ledger API"}
#
#
# # Example route using Bearer token authentication
# @app.get("/test-auth", tags=["auth"])
# def test_auth(token: HTTPAuthorizationCredentials = Depends(get_current_user)):
#     """
#     Test authentication by requiring a Bearer token.
#     """
#     return {"message": "You're authenticated!", "token": token}
#
#
# # Include versioned routers and apply authentication globally
# app.include_router(auth.router, prefix="/api/v1/auth", tags=["auth"])
# app.include_router(
#     uploads.router, prefix="/api/v1/uploads", tags=["uploads"], dependencies=[Depends(get_current_user)]
# )
# app.include_router(
#     matches.router, prefix="/api/v1/matches", tags=["matches"], dependencies=[Depends(get_current_user)]
# )
# app.include_router(
#     journal.router, prefix="/api/v1/journal", tags=["journal"], dependencies=[Depends(get_current_user)]
# )
