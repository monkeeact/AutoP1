"""Knowledge Graph Schema Definition"""

from datetime import datetime
from enum import Enum
from typing import Dict, List, Optional, Any
from pydantic import BaseModel, Field
from uuid import uuid4


class NodeType(str, Enum):
    """Types of nodes in the knowledge graph"""
    SUPPLIER = "Supplier"
    PRODUCT = "Product"
    CONTRACT = "Contract"
    PURCHASE_ORDER = "PurchaseOrder"
    REQUIREMENT = "Requirement"
    CATEGORY = "Category"
    USER = "User"
    ORGANIZATION = "Organization"


class RelationshipType(str, Enum):
    """Types of relationships in the knowledge graph"""
    SUPPLIES = "SUPPLIES"
    HAS_CONTRACT = "HAS_CONTRACT"
    ORDERS = "ORDERS"
    REQUIRES = "REQUIRES"
    BELONGS_TO_CATEGORY = "BELONGS_TO_CATEGORY"
    PREFERRED_SUPPLIER = "PREFERRED_SUPPLIER"
    COMPETITOR_OF = "COMPETITOR_OF"
    APPROVED_BY = "APPROVED_BY"
    SUBSTITUTABLE_WITH = "SUBSTITUTABLE_WITH"
    PART_OF = "PART_OF"


class Node(BaseModel):
    """Base node in the knowledge graph"""
    id: str = Field(default_factory=lambda: str(uuid4()))
    node_type: NodeType
    properties: Dict[str, Any] = Field(default_factory=dict)
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)


class Relationship(BaseModel):
    """Base relationship in the knowledge graph"""
    id: str = Field(default_factory=lambda: str(uuid4()))
    relationship_type: RelationshipType
    source_id: str
    target_id: str
    properties: Dict[str, Any] = Field(default_factory=dict)
    created_at: datetime = Field(default_factory=datetime.utcnow)


class SupplierStatus(str, Enum):
    """Supplier status"""
    ACTIVE = "active"
    INACTIVE = "inactive"
    PENDING_APPROVAL = "pending_approval"
    BLACKLISTED = "blacklisted"


class Supplier(BaseModel):
    """Supplier entity in knowledge graph"""
    id: str = Field(default_factory=lambda: str(uuid4()))
    name: str
    status: SupplierStatus = SupplierStatus.ACTIVE
    rating: float = Field(ge=0, le=5, default=0)
    reliability_score: float = Field(ge=0, le=1, default=0.5)
    location: str
    contact_email: str
    contact_phone: Optional[str] = None
    payment_terms: Optional[str] = None
    lead_time_days: int = 7
    minimum_order_value: float = 0
    certifications: List[str] = Field(default_factory=list)
    tags: List[str] = Field(default_factory=list)
    metadata: Dict[str, Any] = Field(default_factory=dict)
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)


class Product(BaseModel):
    """Product entity in knowledge graph"""
    id: str = Field(default_factory=lambda: str(uuid4()))
    sku: str
    name: str
    description: str
    category: str
    unit_of_measure: str = "piece"
    current_price: float
    specifications: Dict[str, Any] = Field(default_factory=dict)
    tags: List[str] = Field(default_factory=list)
    metadata: Dict[str, Any] = Field(default_factory=dict)
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)


class ContractStatus(str, Enum):
    """Contract status"""
    DRAFT = "draft"
    ACTIVE = "active"
    EXPIRED = "expired"
    TERMINATED = "terminated"


class Contract(BaseModel):
    """Contract entity in knowledge graph"""
    id: str = Field(default_factory=lambda: str(uuid4()))
    contract_number: str
    supplier_id: str
    status: ContractStatus = ContractStatus.DRAFT
    start_date: datetime
    end_date: datetime
    total_value: float
    terms: Dict[str, Any] = Field(default_factory=dict)
    products: List[str] = Field(default_factory=list)  # Product IDs
    metadata: Dict[str, Any] = Field(default_factory=dict)
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)


class PurchaseOrderStatus(str, Enum):
    """Purchase order status"""
    DRAFT = "draft"
    PENDING_APPROVAL = "pending_approval"
    APPROVED = "approved"
    SENT = "sent"
    RECEIVED = "received"
    CANCELLED = "cancelled"


class PurchaseOrder(BaseModel):
    """Purchase order entity in knowledge graph"""
    id: str = Field(default_factory=lambda: str(uuid4()))
    po_number: str
    supplier_id: str
    status: PurchaseOrderStatus = PurchaseOrderStatus.DRAFT
    order_date: datetime = Field(default_factory=datetime.utcnow)
    expected_delivery_date: Optional[datetime] = None
    total_amount: float
    items: List[Dict[str, Any]] = Field(default_factory=list)
    shipping_address: Dict[str, str] = Field(default_factory=dict)
    metadata: Dict[str, Any] = Field(default_factory=dict)
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)


class RequirementPriority(str, Enum):
    """Requirement priority"""
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    URGENT = "urgent"


class Requirement(BaseModel):
    """Procurement requirement entity"""
    id: str = Field(default_factory=lambda: str(uuid4()))
    title: str
    description: str
    priority: RequirementPriority = RequirementPriority.MEDIUM
    quantity: float
    budget: float
    required_by: datetime
    category: str
    specifications: Dict[str, Any] = Field(default_factory=dict)
    status: str = "open"
    metadata: Dict[str, Any] = Field(default_factory=dict)
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)
