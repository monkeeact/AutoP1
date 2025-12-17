# AI Agentic Autonomous Procurement Platform

An intelligent, autonomous procurement system that uses AI agents and knowledge graphs to optimize purchasing decisions, supplier relationships, and procurement workflows.

## 🚀 ALL ROADMAP PHASES COMPLETE!

✅ **Phase 1**: Interactive Supply Chain Graph Visualization
✅ **Phase 2**: LLM Integration + RAG Contract Analysis
✅ **Phase 3**: Human-in-the-Loop Approval Workflows
✅ **Phase 4**: Production Database + ERP Connectors

## Features

### Backend
- 🤖 **Autonomous AI Agents**: 4 specialized agents with LLM reasoning
- 🧠 **Claude API Integration**: Natural language understanding & function calling
- 📚 **RAG System**: Contract analysis with vector search
- 🕸️ **Knowledge Graph**: NetworkX (dev) + Neo4j (production)
- ✅ **Approval Workflows**: Human-in-the-loop with auto-approval rules
- 🔗 **ERP Connectors**: SAP & Oracle integration (mock)
- 📊 **Decision Engine**: MCDA, EOQ, portfolio optimization
- 🎯 **Risk Assessment**: Multi-factor risk scoring
- 💰 **Negotiation Simulation**: Game theory-based pricing

### Frontend
- 🖼️ **Interactive Graph**: React Flow with drag-and-drop
- 📱 **Modern UI**: React + TypeScript + Tailwind CSS
- 📈 **Real-time Dashboard**: KPIs and analytics
- ✅ **Approval Queue**: Review and approve AI decisions
- 📊 **Supplier Details**: Performance metrics and risk scores
- 🎨 **Responsive Design**: Works on all devices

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

### Backend Setup
```bash
# Install dependencies
pip install -r requirements.txt

# Set up environment
cp .env.example .env

# Add your Anthropic API key to .env
# ANTHROPIC_API_KEY=your_key_here

# Run the platform
python main.py

# API available at: http://localhost:8000
# API docs: http://localhost:8000/docs
```

### Frontend Setup
```bash
cd frontend

# Install dependencies
npm install

# Run development server
npm run dev

# Frontend available at: http://localhost:5173
```

### Demo Workflow
```bash
# Populate with test data
python examples/demo_workflow.py

# Then open http://localhost:5173 in your browser
```

## Components

### Knowledge Graph
- Entities: Suppliers, Products, Contracts, Purchase Orders, Users
- Relationships: Supplies, HasContract, PreferredSupplier, CompetitorOf
- Query engine for complex relationship traversal

### Autonomous Agents
- **Buyer Agent**: Analyzes requirements and makes purchase decisions
  - LLM-enhanced with Claude API
  - Function calling for supplier evaluation
  - Natural language reasoning
- **Negotiation Agent**: Handles price negotiations and contract terms
- **Market Intelligence Agent**: Monitors market trends and pricing
- **Risk Assessment Agent**: Evaluates supplier and financial risks

### AI Decision Engine
- Multi-criteria decision analysis (MCDA)
- Economic Order Quantity (EOQ) optimization
- Portfolio optimization for supplier diversification
- Price trend prediction
- Total Cost of Ownership (TCO) analysis

### RAG System
- Contract clause indexing with ChromaDB
- Semantic search with sentence transformers
- LLM-powered contract analysis
- Retrieval Augmented Generation

### Human-in-the-Loop
- Approval workflows with priority-based routing
- Auto-approve rules (< $10k + low risk)
- Feedback mechanism for agent learning
- Real-time approval queue UI

### Production Features
- Neo4j graph database adapter
- SAP ERP connector (mock)
- Oracle ERP connector (mock)
- Scalable architecture

## Documentation

- 📖 [API Guide](docs/API_GUIDE.md) - Complete API reference
- 🏗️ [Architecture](docs/ARCHITECTURE.md) - System design and patterns
- ✅ [Implementation Complete](docs/IMPLEMENTATION_COMPLETE.md) - Full roadmap status

## Technology Stack

**Backend:**
- Python 3.11+ with FastAPI
- Anthropic Claude API (LLM)
- NetworkX / Neo4j (Knowledge Graph)
- ChromaDB + Sentence Transformers (RAG)
- NumPy & Scikit-learn (Optimization)

**Frontend:**
- React 18 + TypeScript
- React Flow (Graph Visualization)
- TanStack Query (State Management)
- Tailwind CSS (Styling)
- Recharts (Analytics)

## Project Structure

```
AutoP1/
├── src/                      # Backend
│   ├── agents/              # Autonomous AI agents
│   │   ├── llm_buyer_agent.py
│   │   ├── negotiation_agent.py
│   │   └── ...
│   ├── ai/                  # Decision engine & RAG
│   ├── knowledge_graph/     # Graph database
│   ├── services/            # Business logic
│   ├── api/                 # REST API
│   └── integrations/        # ERP connectors
├── frontend/                # React frontend
│   ├── src/
│   │   ├── components/     # UI components
│   │   ├── lib/            # API client
│   │   └── App.tsx
├── tests/                   # Test suite
├── examples/                # Demo workflows
└── docs/                    # Documentation
```

## License

MIT
