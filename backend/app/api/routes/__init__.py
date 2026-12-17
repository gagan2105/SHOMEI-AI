"""SHOMEI AI - API Routes"""

from fastapi import APIRouter

from app.api.routes import auth, organizations, users

router = APIRouter()

# Stage 1 core routes (wired, DB-backed, RBAC-enforced)
router.include_router(auth.router, prefix="/auth", tags=["Authentication"])
router.include_router(organizations.router, prefix="/organizations", tags=["Organizations"])
router.include_router(users.router, prefix="/users", tags=["Users"])

# Pending stages (not yet wired into live routers):
# - Stage 2: documents, reconciliation
# - Stage 3: investigations, evidence, repairs, audit
# - Stage 4: blockchain
# - Stage 5: slm
