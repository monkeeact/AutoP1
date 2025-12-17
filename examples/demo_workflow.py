"""
Demo Workflow: Complete Procurement Process

This script demonstrates the full autonomous procurement workflow:
1. Create suppliers and products
2. Create a procurement requirement
3. Let AI agents process the requirement
4. Review the results
"""

import asyncio
import sys
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from src.knowledge_graph import (
    KnowledgeGraph,
    Supplier,
    Product,
    Requirement,
    RequirementPriority,
)
from src.services import (
    SupplierService,
    ProductService,
    ProcurementService,
)
from datetime import datetime, timedelta
from loguru import logger


async def main():
    """Run demo workflow"""
    logger.info("🚀 Starting Autonomous Procurement Demo")

    # Initialize
    kg = KnowledgeGraph()
    supplier_service = SupplierService(kg)
    product_service = ProductService(kg)
    procurement_service = ProcurementService(kg)

    # Step 1: Create Suppliers
    logger.info("\n📦 Step 1: Creating suppliers...")

    suppliers = [
        {
            "name": "TechSupply Inc",
            "location": "San Francisco, CA",
            "contact_email": "sales@techsupply.com",
            "rating": 4.5,
            "reliability_score": 0.88,
            "lead_time_days": 5,
            "tags": ["Electronics", "Hardware"],
            "certifications": ["ISO 9001", "RoHS"],
        },
        {
            "name": "Global Electronics",
            "location": "New York, NY",
            "contact_email": "info@globalelec.com",
            "rating": 4.2,
            "reliability_score": 0.82,
            "lead_time_days": 7,
            "tags": ["Electronics", "Components"],
            "certifications": ["ISO 9001"],
        },
        {
            "name": "FastShip Components",
            "location": "Austin, TX",
            "contact_email": "orders@fastship.com",
            "rating": 4.8,
            "reliability_score": 0.92,
            "lead_time_days": 3,
            "tags": ["Electronics", "Express"],
            "certifications": ["ISO 9001", "ISO 14001"],
        },
    ]

    supplier_ids = []
    for s_data in suppliers:
        supplier = supplier_service.create_supplier(s_data)
        supplier_ids.append(supplier.id)
        logger.info(f"✓ Created supplier: {s_data['name']}")

    # Step 2: Create Products
    logger.info("\n📱 Step 2: Creating products...")

    products = [
        {
            "sku": "CHIP-001",
            "name": "ARM Processor A72",
            "description": "High-performance ARM processor",
            "category": "Electronics",
            "current_price": 45.50,
            "unit_of_measure": "piece",
        },
        {
            "sku": "MEM-002",
            "name": "DDR4 RAM 16GB",
            "description": "16GB DDR4 memory module",
            "category": "Electronics",
            "current_price": 65.00,
            "unit_of_measure": "piece",
        },
    ]

    product_ids = []
    for p_data in products:
        product = product_service.create_product(p_data)
        product_ids.append(product.id)
        logger.info(f"✓ Created product: {p_data['name']}")

        # Link products to suppliers
        for supplier_id in supplier_ids[:2]:  # Link to first 2 suppliers
            product_service.link_product_to_supplier(
                product.id, supplier_id, p_data["current_price"]
            )

    # Step 3: Create Procurement Requirement
    logger.info("\n📋 Step 3: Creating procurement requirement...")

    requirement_data = {
        "title": "Q1 Electronics Components",
        "description": "Need ARM processors and RAM modules for production",
        "priority": RequirementPriority.HIGH,
        "quantity": 100,
        "budget": 5000.00,
        "required_by": datetime.utcnow() + timedelta(days=21),
        "category": "Electronics",
        "specifications": {
            "quality": "industrial_grade",
            "warranty": "1_year",
        },
    }

    requirement = await procurement_service.create_requirement(requirement_data)
    logger.info(f"✓ Created requirement: {requirement.title}")

    # Step 4: Process Requirement with AI Agents
    logger.info("\n🤖 Step 4: Processing with autonomous AI agents...")
    logger.info("   - Market Intelligence Agent analyzing market...")
    logger.info("   - Buyer Agent selecting optimal supplier...")
    logger.info("   - Risk Assessment Agent evaluating risks...")
    logger.info("   - Negotiation Agent optimizing terms...")

    workflow_result = await procurement_service.process_requirement(
        requirement.id, auto_approve=True
    )

    # Step 5: Display Results
    logger.info("\n✅ Step 5: Workflow Complete!")
    logger.info(f"Status: {workflow_result['status']}")

    for step in workflow_result["steps"]:
        step_name = step["step"]
        logger.info(f"\n📊 {step_name.replace('_', ' ').title()}:")

        if step_name == "market_intelligence":
            report = step["result"].get("report", {})
            market_analysis = report.get("market_analysis", {})
            logger.info(
                f"   Competition Level: {market_analysis.get('competition_level', 'N/A')}"
            )
            logger.info(
                f"   Supplier Count: {market_analysis.get('supplier_count', 0)}"
            )

        elif step_name == "buyer_selection":
            po = step["result"].get("purchase_order", {})
            logger.info(f"   PO Number: {po.get('po_number', 'N/A')}")
            logger.info(f"   Total Amount: ${po.get('total_amount', 0):.2f}")

        elif step_name == "risk_assessment":
            report = step["result"].get("report", {})
            assessment = report.get("risk_assessment", {})
            logger.info(
                f"   Risk Level: {assessment.get('overall_risk_level', 'N/A')}"
            )
            logger.info(
                f"   Risk Score: {assessment.get('overall_risk_score', 0):.3f}"
            )

        elif step_name == "negotiation":
            neg_result = step["result"].get("negotiation_result", {})
            if neg_result:
                logger.info(
                    f"   Final Price: ${neg_result.get('final_price', 0):.2f}"
                )
                logger.info(
                    f"   Savings: ${neg_result.get('savings', 0):.2f}"
                )

    # Step 6: Show Analytics
    logger.info("\n📈 Step 6: Analytics Dashboard")
    stats = kg.get_statistics()
    logger.info(f"   Total Nodes: {stats['total_nodes']}")
    logger.info(f"   Total Relationships: {stats['total_relationships']}")
    logger.info(f"   Suppliers: {stats['node_types'].get('Supplier', 0)}")
    logger.info(f"   Products: {stats['node_types'].get('Product', 0)}")
    logger.info(
        f"   Purchase Orders: {stats['node_types'].get('PurchaseOrder', 0)}"
    )

    logger.info("\n🎉 Demo Complete!")
    logger.info(
        "\nNext Steps:"
    )
    logger.info("  - Start the API server: python main.py")
    logger.info("  - View API docs: http://localhost:8000/docs")
    logger.info("  - Explore endpoints for suppliers, products, and procurement")


if __name__ == "__main__":
    asyncio.run(main())
