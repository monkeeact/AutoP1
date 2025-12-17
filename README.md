# AI Agentic Autonomous Procurement Platform

An intelligent, autonomous procurement system that uses AI agents and knowledge graphs to optimize purchasing decisions, supplier relationships, and procurement workflows.

## Features

- 🤖 **Autonomous Buyer Agents**: AI agents that make intelligent procurement decisions
- 🕸️ **Knowledge Graph**: Graph-based data model for suppliers, products, contracts, and relationships
- 🧠 **AI Decision Engine**: ML-powered optimization for pricing, supplier selection, and negotiations
- 📊 **Real-time Analytics**: Monitor procurement activities and performance metrics
- 🔄 **Workflow Automation**: Automated RFQ, PO generation, and approval workflows
- 🔍 **Smart Recommendations**: AI-driven supplier and product recommendations

## Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                    API Layer (FastAPI)                      │
├─────────────────────────────────────────────────────────────┤
│  Agent Orchestrator │ Knowledge Graph │ Decision Engine    │
├─────────────────────────────────────────────────────────────┤
│  Buyer Agents │ Supplier Agents │ Negotiation Agents       │
├─────────────────────────────────────────────────────────────┤
│  Knowledge Graph DB │ Vector Store │ Event Store           │
└─────────────────────────────────────────────────────────────┘
```

## Quick Start

```bash
# Install dependencies
pip install -r requirements.txt

# Set up environment
cp .env.example .env

# Run the platform
python main.py

# Access API docs
http://localhost:8000/docs
```

## Components

### Knowledge Graph
- Entities: Suppliers, Products, Contracts, Purchase Orders, Users
- Relationships: Supplies, HasContract, PreferredSupplier, CompetitorOf
- Query engine for complex relationship traversal

### Autonomous Agents
- **Buyer Agent**: Analyzes requirements and makes purchase decisions
- **Negotiation Agent**: Handles price negotiations and contract terms
- **Market Intelligence Agent**: Monitors market trends and pricing
- **Risk Assessment Agent**: Evaluates supplier and financial risks

### AI Decision Engine
- Multi-criteria decision analysis (MCDA)
- Reinforcement learning for optimal supplier selection
- Predictive analytics for demand forecasting
- Natural language processing for RFQ analysis

## License

MIT
