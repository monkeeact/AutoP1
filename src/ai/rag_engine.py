"""RAG (Retrieval Augmented Generation) Engine for Contract Analysis"""

from typing import List, Dict, Any, Optional
import os
from loguru import logger

try:
    import chromadb
    from sentence_transformers import SentenceTransformer
    CHROMA_AVAILABLE = True
except ImportError:
    CHROMA_AVAILABLE = False
    logger.warning("ChromaDB or sentence-transformers not available")


class ContractRAG:
    """
    RAG system for contract clause retrieval and analysis.
    Stores contract clauses as embeddings for semantic search.
    """

    def __init__(self, persist_directory: str = "./chroma_db"):
        if not CHROMA_AVAILABLE:
            logger.error("ChromaDB dependencies not installed")
            self.enabled = False
            return

        self.enabled = True
        self.persist_directory = persist_directory

        try:
            # Initialize ChromaDB
            self.client = chromadb.PersistentClient(path=persist_directory)
            self.collection = self.client.get_or_create_collection(
                name="contracts",
                metadata={"description": "Contract clauses and terms"}
            )

            # Initialize embedding model
            self.encoder = SentenceTransformer('all-MiniLM-L6-v2')

            logger.info("Contract RAG system initialized")

        except Exception as e:
            logger.error(f"Failed to initialize RAG system: {e}")
            self.enabled = False

    def index_contract(
        self,
        contract_id: str,
        clauses: List[Dict[str, Any]]
    ) -> bool:
        """
        Index contract clauses into the vector store.

        Args:
            contract_id: Unique identifier for the contract
            clauses: List of clause dictionaries with 'number', 'title', and 'text'

        Returns:
            Success status
        """
        if not self.enabled:
            logger.warning("RAG system not enabled")
            return False

        try:
            for clause in clauses:
                clause_id = f"{contract_id}_{clause['number']}"
                text = f"{clause.get('title', '')}: {clause['text']}"

                # Generate embedding
                embedding = self.encoder.encode(text).tolist()

                # Store in ChromaDB
                self.collection.add(
                    ids=[clause_id],
                    embeddings=[embedding],
                    documents=[text],
                    metadatas=[{
                        "contract_id": contract_id,
                        "clause_number": clause['number'],
                        "title": clause.get('title', ''),
                        "category": clause.get('category', 'general'),
                    }]
                )

            logger.info(f"Indexed {len(clauses)} clauses for contract {contract_id}")
            return True

        except Exception as e:
            logger.error(f"Failed to index contract: {e}")
            return False

    def retrieve_relevant_clauses(
        self,
        query: str,
        top_k: int = 3,
        contract_id: Optional[str] = None
    ) -> List[Dict[str, Any]]:
        """
        Retrieve relevant contract clauses for a query.

        Args:
            query: Search query (e.g., "force majeure", "payment terms")
            top_k: Number of results to return
            contract_id: Optional filter by specific contract

        Returns:
            List of relevant clauses with metadata
        """
        if not self.enabled:
            logger.warning("RAG system not enabled")
            return []

        try:
            # Generate query embedding
            query_embedding = self.encoder.encode(query).tolist()

            # Build where clause
            where_clause = None
            if contract_id:
                where_clause = {"contract_id": contract_id}

            # Query ChromaDB
            results = self.collection.query(
                query_embeddings=[query_embedding],
                n_results=top_k,
                where=where_clause
            )

            # Format results
            clauses = []
            if results['documents'] and len(results['documents']) > 0:
                for i in range(len(results['documents'][0])):
                    clauses.append({
                        "text": results['documents'][0][i],
                        "metadata": results['metadatas'][0][i],
                        "distance": results['distances'][0][i] if 'distances' in results else None,
                    })

            logger.info(f"Retrieved {len(clauses)} clauses for query: {query}")
            return clauses

        except Exception as e:
            logger.error(f"Failed to retrieve clauses: {e}")
            return []

    def analyze_contract_with_llm(
        self,
        contract_id: str,
        question: str,
        llm_client: Any = None
    ) -> Dict[str, Any]:
        """
        Analyze contract using RAG + LLM.

        Args:
            contract_id: Contract to analyze
            question: Question about the contract
            llm_client: LLM client (e.g., Anthropic)

        Returns:
            Analysis result with retrieved clauses and LLM answer
        """
        if not self.enabled:
            return {"error": "RAG system not enabled"}

        # Retrieve relevant clauses
        clauses = self.retrieve_relevant_clauses(
            query=question,
            top_k=5,
            contract_id=contract_id
        )

        if not clauses:
            return {
                "question": question,
                "answer": "No relevant clauses found",
                "clauses": []
            }

        # If LLM client provided, use it for analysis
        if llm_client:
            try:
                # Prepare context from retrieved clauses
                context = "\n\n".join([
                    f"Clause {c['metadata']['clause_number']}: {c['text']}"
                    for c in clauses
                ])

                response = llm_client.messages.create(
                    model="claude-3-5-sonnet-20241022",
                    max_tokens=1024,
                    messages=[{
                        "role": "user",
                        "content": f"""You are a contract analysis expert.

**Contract Clauses:**
{context}

**Question:**
{question}

Analyze the relevant clauses and provide a clear, concise answer.
Cite specific clause numbers in your response."""
                    }]
                )

                answer = response.content[0].text

                return {
                    "question": question,
                    "answer": answer,
                    "clauses": clauses,
                    "contract_id": contract_id,
                }

            except Exception as e:
                logger.error(f"LLM analysis failed: {e}")

        # Return clauses without LLM analysis
        return {
            "question": question,
            "answer": "Retrieved relevant clauses (LLM analysis not available)",
            "clauses": clauses,
            "contract_id": contract_id,
        }

    def delete_contract(self, contract_id: str) -> bool:
        """Delete all clauses for a contract"""
        if not self.enabled:
            return False

        try:
            # Get all clause IDs for this contract
            results = self.collection.get(
                where={"contract_id": contract_id}
            )

            if results['ids']:
                self.collection.delete(ids=results['ids'])
                logger.info(f"Deleted {len(results['ids'])} clauses for contract {contract_id}")
                return True

            return False

        except Exception as e:
            logger.error(f"Failed to delete contract: {e}")
            return False

    def get_statistics(self) -> Dict[str, Any]:
        """Get RAG system statistics"""
        if not self.enabled:
            return {"enabled": False}

        try:
            count = self.collection.count()
            return {
                "enabled": True,
                "total_clauses": count,
                "collection_name": self.collection.name,
            }
        except Exception as e:
            logger.error(f"Failed to get statistics: {e}")
            return {"enabled": False, "error": str(e)}


# Example usage helper
def index_sample_contract():
    """Index a sample contract for testing"""
    rag = ContractRAG()

    if not rag.enabled:
        print("RAG system not enabled")
        return

    # Sample contract clauses
    clauses = [
        {
            "number": "1.1",
            "title": "Payment Terms",
            "text": "Payment shall be made within 30 days of invoice date. Late payments will incur a 1.5% monthly interest charge.",
            "category": "payment"
        },
        {
            "number": "2.1",
            "title": "Force Majeure",
            "text": "Neither party shall be liable for failure to perform due to circumstances beyond reasonable control, including acts of God, war, strikes, or natural disasters.",
            "category": "liability"
        },
        {
            "number": "3.1",
            "title": "Delivery Terms",
            "text": "Supplier shall deliver products within 7 business days of order confirmation. Delivery delays beyond 14 days permit buyer cancellation.",
            "category": "delivery"
        },
        {
            "number": "4.1",
            "title": "Quality Standards",
            "text": "All products must meet ISO 9001 quality standards. Buyer may reject non-conforming goods within 10 days of delivery.",
            "category": "quality"
        },
        {
            "number": "5.1",
            "title": "Warranty",
            "text": "Supplier warrants products for 12 months from delivery date. Defective products will be replaced at no charge.",
            "category": "warranty"
        },
    ]

    rag.index_contract("CONTRACT-001", clauses)
    print("Sample contract indexed successfully")

    # Test retrieval
    results = rag.retrieve_relevant_clauses("What happens if payment is late?")
    print(f"\nRetrieved {len(results)} relevant clauses")
    for result in results:
        print(f"- {result['metadata']['title']}: {result['text'][:100]}...")
