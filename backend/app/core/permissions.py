"""SHOMEI AI - Role-Based Access Control"""

from enum import Enum
from typing import Set, Dict, List
from dataclasses import dataclass, field


class Role(str, Enum):
    """System roles with hierarchical permissions."""
    SUPER_ADMIN = "super_admin"
    ORG_ADMIN = "org_admin"
    AUDITOR = "auditor"
    ACCOUNTANT = "accountant"
    FINANCE_MANAGER = "finance_manager"
    VIEWER = "viewer"


class Permission(str, Enum):
    """Granular permissions for fine-grained access control."""

    # Organization
    ORG_CREATE = "org:create"
    ORG_READ = "org:read"
    ORG_UPDATE = "org:update"
    ORG_DELETE = "org:delete"
    ORG_MANAGE_MEMBERS = "org:manage_members"
    ORG_MANAGE_SETTINGS = "org:manage_settings"

    # Users
    USER_CREATE = "user:create"
    USER_READ = "user:read"
    USER_UPDATE = "user:update"
    USER_DELETE = "user:delete"
    USER_MANAGE_ROLES = "user:manage_roles"

    # Documents
    DOCUMENT_UPLOAD = "document:upload"
    DOCUMENT_READ = "document:read"
    DOCUMENT_UPDATE = "document:update"
    DOCUMENT_DELETE = "document:delete"
    DOCUMENT_PROCESS = "document:process"
    DOCUMENT_EXPORT = "document:export"

    # Reconciliation
    RECONCILIATION_RUN = "reconciliation:run"
    RECONCILIATION_READ = "reconciliation:read"
    RECONCILIATION_MANAGE = "reconciliation:manage"

    # Investigation
    INVESTIGATION_CREATE = "investigation:create"
    INVESTIGATION_READ = "investigation:read"
    INVESTIGATION_UPDATE = "investigation:update"
    INVESTIGATION_RUN_AGENT = "investigation:run_agent"
    INVESTIGATION_APPROVE = "investigation:approve"

    # Evidence
    EVIDENCE_READ = "evidence:read"
    EVIDENCE_MANAGE = "evidence:manage"

    # Repair Sandbox
    REPAIR_CREATE = "repair:create"
    REPAIR_READ = "repair:read"
    REPAIR_SIMULATE = "repair:simulate"
    REPAIR_APPROVE = "repair:approve"

    # Blockchain
    BLOCKCHAIN_REGISTER = "blockchain:register"
    BLOCKCHAIN_VERIFY = "blockchain:verify"
    BLOCKCHAIN_READ = "blockchain:read"

    # SLM Lab
    SLM_READ = "slm:read"
    SLM_TRAIN = "slm:train"
    SLM_DEPLOY = "slm:deploy"

    # Audit
    AUDIT_READ = "audit:read"
    AUDIT_EXPORT = "audit:export"

    # System
    SYSTEM_ADMIN = "system:admin"
    SYSTEM_MONITOR = "system:monitor"


# Role-Permission Mapping
ROLE_PERMISSIONS: Dict[Role, Set[Permission]] = {
    Role.SUPER_ADMIN: {
        perm for perm in Permission
    },
    Role.ORG_ADMIN: {
        Permission.ORG_READ,
        Permission.ORG_UPDATE,
        Permission.ORG_MANAGE_MEMBERS,
        Permission.ORG_MANAGE_SETTINGS,
        Permission.USER_CREATE,
        Permission.USER_READ,
        Permission.USER_UPDATE,
        Permission.USER_MANAGE_ROLES,
        Permission.DOCUMENT_UPLOAD,
        Permission.DOCUMENT_READ,
        Permission.DOCUMENT_UPDATE,
        Permission.DOCUMENT_DELETE,
        Permission.DOCUMENT_PROCESS,
        Permission.DOCUMENT_EXPORT,
        Permission.RECONCILIATION_RUN,
        Permission.RECONCILIATION_READ,
        Permission.RECONCILIATION_MANAGE,
        Permission.INVESTIGATION_CREATE,
        Permission.INVESTIGATION_READ,
        Permission.INVESTIGATION_UPDATE,
        Permission.INVESTIGATION_RUN_AGENT,
        Permission.INVESTIGATION_APPROVE,
        Permission.EVIDENCE_READ,
        Permission.EVIDENCE_MANAGE,
        Permission.REPAIR_CREATE,
        Permission.REPAIR_READ,
        Permission.REPAIR_SIMULATE,
        Permission.REPAIR_APPROVE,
        Permission.BLOCKCHAIN_REGISTER,
        Permission.BLOCKCHAIN_VERIFY,
        Permission.BLOCKCHAIN_READ,
        Permission.SLM_READ,
        Permission.SLM_TRAIN,
        Permission.SLM_DEPLOY,
        Permission.AUDIT_READ,
        Permission.AUDIT_EXPORT,
        Permission.SYSTEM_MONITOR,
    },
    Role.AUDITOR: {
        Permission.ORG_READ,
        Permission.USER_READ,
        Permission.DOCUMENT_READ,
        Permission.DOCUMENT_EXPORT,
        Permission.RECONCILIATION_READ,
        Permission.INVESTIGATION_READ,
        Permission.EVIDENCE_READ,
        Permission.REPAIR_READ,
        Permission.BLOCKCHAIN_VERIFY,
        Permission.BLOCKCHAIN_READ,
        Permission.SLM_READ,
        Permission.AUDIT_READ,
        Permission.AUDIT_EXPORT,
    },
    Role.ACCOUNTANT: {
        Permission.ORG_READ,
        Permission.USER_READ,
        Permission.DOCUMENT_UPLOAD,
        Permission.DOCUMENT_READ,
        Permission.DOCUMENT_UPDATE,
        Permission.DOCUMENT_PROCESS,
        Permission.DOCUMENT_EXPORT,
        Permission.RECONCILIATION_RUN,
        Permission.RECONCILIATION_READ,
        Permission.RECONCILIATION_MANAGE,
        Permission.INVESTIGATION_CREATE,
        Permission.INVESTIGATION_READ,
        Permission.INVESTIGATION_UPDATE,
        Permission.INVESTIGATION_RUN_AGENT,
        Permission.EVIDENCE_READ,
        Permission.EVIDENCE_MANAGE,
        Permission.REPAIR_CREATE,
        Permission.REPAIR_READ,
        Permission.REPAIR_SIMULATE,
        Permission.BLOCKCHAIN_REGISTER,
        Permission.BLOCKCHAIN_VERIFY,
        Permission.BLOCKCHAIN_READ,
        Permission.SLM_READ,
    },
    Role.FINANCE_MANAGER: {
        Permission.ORG_READ,
        Permission.ORG_MANAGE_MEMBERS,
        Permission.USER_READ,
        Permission.USER_UPDATE,
        Permission.DOCUMENT_UPLOAD,
        Permission.DOCUMENT_READ,
        Permission.DOCUMENT_UPDATE,
        Permission.DOCUMENT_PROCESS,
        Permission.DOCUMENT_EXPORT,
        Permission.RECONCILIATION_RUN,
        Permission.RECONCILIATION_READ,
        Permission.RECONCILIATION_MANAGE,
        Permission.INVESTIGATION_CREATE,
        Permission.INVESTIGATION_READ,
        Permission.INVESTIGATION_UPDATE,
        Permission.INVESTIGATION_RUN_AGENT,
        Permission.INVESTIGATION_APPROVE,
        Permission.EVIDENCE_READ,
        Permission.EVIDENCE_MANAGE,
        Permission.REPAIR_CREATE,
        Permission.REPAIR_READ,
        Permission.REPAIR_SIMULATE,
        Permission.REPAIR_APPROVE,
        Permission.BLOCKCHAIN_REGISTER,
        Permission.BLOCKCHAIN_VERIFY,
        Permission.BLOCKCHAIN_READ,
        Permission.SLM_READ,
        Permission.AUDIT_READ,
    },
    Role.VIEWER: {
        Permission.ORG_READ,
        Permission.USER_READ,
        Permission.DOCUMENT_READ,
        Permission.RECONCILIATION_READ,
        Permission.INVESTIGATION_READ,
        Permission.EVIDENCE_READ,
        Permission.REPAIR_READ,
        Permission.BLOCKCHAIN_READ,
        Permission.SLM_READ,
        Permission.AUDIT_READ,
    },
}


@dataclass
class PermissionContext:
    """Context for permission checking."""
    user_id: str
    organization_id: str
    roles: List[Role] = field(default_factory=list)
    permissions: Set[Permission] = field(default_factory=set)

    def __post_init__(self):
        # Aggregate permissions from all roles
        for role in self.roles:
            self.permissions.update(ROLE_PERMISSIONS.get(role, set()))

    def has_permission(self, permission: Permission) -> bool:
        """Check if context has a specific permission."""
        return permission in self.permissions

    def has_any_permission(self, permissions: List[Permission]) -> bool:
        """Check if context has any of the given permissions."""
        return any(p in self.permissions for p in permissions)

    def has_all_permissions(self, permissions: List[Permission]) -> bool:
        """Check if context has all of the given permissions."""
        return all(p in self.permissions for p in permissions)

    def can_access_organization(self, org_id: str) -> bool:
        """Check if user can access the organization."""
        return self.organization_id == org_id or Role.SUPER_ADMIN in self.roles


def get_role_permissions(role: Role) -> Set[Permission]:
    """Get permissions for a role."""
    return ROLE_PERMISSIONS.get(role, set())


def get_highest_role(roles: List[Role]) -> Role:
    """Get the highest priority role from a list."""
    role_hierarchy = [
        Role.SUPER_ADMIN,
        Role.ORG_ADMIN,
        Role.FINANCE_MANAGER,
        Role.AUDITOR,
        Role.ACCOUNTANT,
        Role.VIEWER,
    ]
    for role in role_hierarchy:
        if role in roles:
            return role
    return Role.VIEWER