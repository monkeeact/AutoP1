"""FastAPI Application"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from loguru import logger

from .routes import suppliers, products, procurement, analytics, approvals
from ..knowledge_graph import KnowledgeGraph
from ..services import SupplierService, ProductService, ProcurementService
from ..services.approval_service import ApprovalService


def create_app() -> FastAPI:
    """Create and configure FastAPI application"""

    app = FastAPI(
        title="AI Autonomous Procurement Platform",
        description="AI-powered autonomous procurement system with knowledge graph",
        version="1.0.0",
    )

    # CORS middleware
    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],  # Configure appropriately for production
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    # Initialize knowledge graph
    kg = KnowledgeGraph()

    # Initialize services
    supplier_service = SupplierService(kg)
    product_service = ProductService(kg)
    procurement_service = ProcurementService(kg)
    approval_service = ApprovalService(kg)

    # Store in app state
    app.state.kg = kg
    app.state.supplier_service = supplier_service
    app.state.product_service = product_service
    app.state.procurement_service = procurement_service
    app.state.approval_service = approval_service

    # Include routers
    app.include_router(suppliers.router, prefix="/api/v1/suppliers", tags=["Suppliers"])
    app.include_router(products.router, prefix="/api/v1/products", tags=["Products"])
    app.include_router(procurement.router, prefix="/api/v1/procurement", tags=["Procurement"])
    app.include_router(analytics.router, prefix="/api/v1/analytics", tags=["Analytics"])
    app.include_router(approvals.router, prefix="/api/v1/approvals", tags=["Approvals"])

    @app.on_event("startup")
    async def startup_event():
        logger.info("🚀 AI Autonomous Procurement Platform starting up")
        logger.info("📊 Knowledge Graph initialized")
        logger.info("🤖 Autonomous agents ready")
        logger.info("✅ Approval workflows enabled")

    @app.on_event("shutdown")
    async def shutdown_event():
        logger.info("👋 Shutting down AI Autonomous Procurement Platform")

    @app.get("/")
    async def root():
        return {
            "message": "AI Autonomous Procurement Platform",
            "version": "1.0.0",
            "status": "operational",
            "docs": "/docs",
        }

    @app.get("/health")
    async def health_check():
        stats = kg.get_statistics()
        return {
            "status": "healthy",
            "knowledge_graph": stats,
        }

    return app
