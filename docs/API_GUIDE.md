# API Guide

Complete guide to using the AI Autonomous Procurement Platform API.

## Base URL

```
http://localhost:8000
```

## Authentication

Currently, the API is open for development. In production, use JWT authentication:

```bash
# Example with authentication (future)
curl -H "Authorization: Bearer YOUR_TOKEN" \
     http://localhost:8000/api/v1/suppliers
```

## Endpoints

### Health Check

```http
GET /health
```

Response:
```json
{
  "status": "healthy",
  "knowledge_graph": {
    "total_nodes": 150,
    "total_relationships": 320
  }
}
```

---

## Supplier Management

### Create Supplier

```http
POST /api/v1/suppliers
Content-Type: application/json

{
  "name": "TechSupply Inc",
  "location": "San Francisco, CA",
  "contact_email": "sales@techsupply.com",
  "rating": 4.5,
  "reliability_score": 0.85,
  "lead_time_days": 5,
  "tags": ["Electronics", "Hardware"],
  "certifications": ["ISO 9001"]
}
```

### Get Supplier

```http
GET /api/v1/suppliers/{supplier_id}
```

### List Suppliers

```http
GET /api/v1/suppliers?status=active&category=Electronics
```

### Update Supplier

```http
PATCH /api/v1/suppliers/{supplier_id}
Content-Type: application/json

{
  "rating": 4.8,
  "reliability_score": 0.90
}
```

### Get Supplier Performance

```http
GET /api/v1/suppliers/{supplier_id}/performance
```

Response:
```json
{
  "supplier_id": "...",
  "supplier_name": "TechSupply Inc",
  "total_orders": 45,
  "total_value": 125000.00,
  "rating": 4.5,
  "reliability_score": 0.85,
  "lead_time_days": 5
}
```

---

## Product Management

### Create Product

```http
POST /api/v1/products
Content-Type: application/json

{
  "sku": "CHIP-001",
  "name": "ARM Processor A72",
  "description": "High-performance ARM processor",
  "category": "Electronics",
  "current_price": 45.50,
  "unit_of_measure": "piece"
}
```

### Link Product to Supplier

```http
POST /api/v1/products/{product_id}/suppliers
Content-Type: application/json

{
  "supplier_id": "...",
  "price": 42.00
}
```

### Search Products

```http
GET /api/v1/products/search/ARM
```

---

## Procurement Workflows

### Create Requirement

```http
POST /api/v1/procurement/requirements
Content-Type: application/json

{
  "title": "Q1 Electronics Components",
  "description": "Need ARM processors for production",
  "priority": "high",
  "quantity": 100,
  "budget": 5000.00,
  "required_by": "2025-02-15T00:00:00Z",
  "category": "Electronics",
  "specifications": {
    "quality": "industrial_grade"
  }
}
```

### Process Requirement (Trigger AI Agents)

```http
POST /api/v1/procurement/requirements/{requirement_id}/process
```

This endpoint triggers the autonomous procurement workflow:
1. Market Intelligence Agent analyzes market
2. Buyer Agent selects supplier and creates PO
3. Risk Assessment Agent evaluates risks
4. Negotiation Agent optimizes pricing

Response:
```json
{
  "message": "Requirement processed successfully",
  "workflow": {
    "requirement_id": "...",
    "status": "completed",
    "purchase_order_id": "...",
    "steps": [
      {
        "step": "market_intelligence",
        "result": { ... }
      },
      {
        "step": "buyer_selection",
        "result": {
          "purchase_order": {
            "po_number": "PO-20250117-143022",
            "total_amount": 4750.00
          }
        }
      },
      {
        "step": "risk_assessment",
        "result": {
          "report": {
            "risk_assessment": {
              "overall_risk_level": "low"
            }
          }
        }
      },
      {
        "step": "negotiation",
        "result": {
          "negotiation_result": {
            "final_price": 4500.00,
            "savings": 500.00
          }
        }
      }
    ]
  }
}
```

### Get Market Intelligence

```http
POST /api/v1/procurement/market-intelligence/Electronics
```

### Assess Supplier Risk

```http
POST /api/v1/procurement/risk-assessment/{supplier_id}
```

### Negotiate with Supplier

```http
POST /api/v1/procurement/negotiate
Content-Type: application/json

{
  "supplier_id": "...",
  "target_price": 4000.00,
  "quantity": 100
}
```

---

## Analytics

### Dashboard Statistics

```http
GET /api/v1/analytics/dashboard
```

Response:
```json
{
  "knowledge_graph": {
    "total_nodes": 150,
    "total_relationships": 320
  },
  "suppliers": {
    "total": 25,
    "active": 22
  },
  "products": {
    "total": 80
  },
  "purchase_orders": {
    "total": 45,
    "total_value": 125000.00
  },
  "requirements": {
    "total": 30,
    "open": 5
  }
}
```

### Supplier Performance Metrics

```http
GET /api/v1/analytics/suppliers/performance
```

### Spending by Category

```http
GET /api/v1/analytics/spending/by-category
```

### Pricing Trends

```http
GET /api/v1/analytics/trends/pricing?category=Electronics
```

---

## Error Handling

Standard HTTP status codes:
- `200 OK` - Successful request
- `201 Created` - Resource created
- `400 Bad Request` - Invalid input
- `404 Not Found` - Resource not found
- `500 Internal Server Error` - Server error

Error response format:
```json
{
  "detail": "Error message description"
}
```

---

## Rate Limiting

(To be implemented in production)
- 100 requests per minute per IP
- 1000 requests per hour per API key

---

## Examples

### Complete Procurement Flow

```bash
# 1. Create supplier
SUPPLIER_ID=$(curl -X POST http://localhost:8000/api/v1/suppliers \
  -H "Content-Type: application/json" \
  -d '{
    "name": "TechSupply Inc",
    "location": "San Francisco",
    "contact_email": "sales@techsupply.com",
    "rating": 4.5,
    "tags": ["Electronics"]
  }' | jq -r '.id')

# 2. Create product
PRODUCT_ID=$(curl -X POST http://localhost:8000/api/v1/products \
  -H "Content-Type: application/json" \
  -d '{
    "sku": "CHIP-001",
    "name": "ARM Processor",
    "description": "High-performance processor",
    "category": "Electronics",
    "current_price": 45.50
  }' | jq -r '.id')

# 3. Link product to supplier
curl -X POST http://localhost:8000/api/v1/products/$PRODUCT_ID/suppliers \
  -H "Content-Type: application/json" \
  -d "{\"supplier_id\": \"$SUPPLIER_ID\", \"price\": 42.00}"

# 4. Create requirement
REQ_ID=$(curl -X POST http://localhost:8000/api/v1/procurement/requirements \
  -H "Content-Type: application/json" \
  -d '{
    "title": "Q1 Components",
    "description": "Electronics needed",
    "priority": "high",
    "quantity": 100,
    "budget": 5000.00,
    "required_by": "2025-02-15T00:00:00Z",
    "category": "Electronics"
  }' | jq -r '.id')

# 5. Process with AI agents
curl -X POST http://localhost:8000/api/v1/procurement/requirements/$REQ_ID/process
```

---

## Interactive API Documentation

Visit http://localhost:8000/docs for interactive Swagger UI documentation where you can test all endpoints directly.
