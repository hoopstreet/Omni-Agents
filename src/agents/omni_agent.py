"""
Omni-Agents AI Assistant - Production Agent
With RAG (Retrieval-Augmented Generation) and GitHub Integration
"""

import os
import json
import logging
from typing import List, Dict, Any, Optional
from datetime import datetime

import vertexai
from vertexai.preview.generative_models import GenerativeModel, Part, HarmCategory, HarmBlockThreshold
from google.cloud import storage, firestore, secretmanager
from google.cloud.aiplatform import gapic as aiplatform_v1

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class OmniAgent:
    """
    Main AI Agent for Omni-Agents platform
    Features: RAG, GitHub integration, Multi-tool execution
    """
    
    def __init__(self, project_id: str = None, region: str = "us-central1"):
        self.project_id = project_id or os.getenv("PROJECT_ID", "gen-lang-client-0858104914")
        self.region = region or os.getenv("REGION", "us-central1")
        self.model_name = os.getenv("GEMINI_MODEL", "gemini-2.0-flash")
        
        # Initialize Vertex AI
        vertexai.init(project=self.project_id, location=self.region)
        self.model = GenerativeModel(self.model_name)
        
        # Initialize clients
        self.storage_client = storage.Client(project=self.project_id)
        self.firestore_client = firestore.Client(project=self.project_id)
        self.secret_client = secretmanager.SecretManagerServiceClient()
        
        # RAG Configuration
        self.rag_bucket = os.getenv("RAG_BUCKET", f"omni-rag-documents-{self.project_id}")
        self.chunk_size = 1000
        self.overlap = 200
        
        logger.info(f"✅ OmniAgent initialized for project {self.project_id}")
    
    def load_documents(self, max_docs: int = 10) -> List[str]:
        """Load documents from RAG bucket"""
        documents = []
        try:
            bucket = self.storage_client.bucket(self.rag_bucket)
            for i, blob in enumerate(bucket.list_blobs()):
                if i >= max_docs:
                    break
                try:
                    content = blob.download_as_text()
                    documents.append(content)
                    logger.info(f"  Loaded: {blob.name}")
                except Exception as e:
                    logger.warning(f"  Failed to load {blob.name}: {e}")
        except Exception as e:
            logger.error(f"  Failed to access bucket: {e}")
        
        return documents
    
    def get_github_context(self) -> str:
        """Get GitHub repository context"""
        try:
            # Check if repository exists locally
            repo_path = os.path.expanduser("~/Omni-Agents")
            if os.path.exists(repo_path):
                # Get recent commits
                import subprocess
                commits = subprocess.check_output(
                    ["git", "log", "--oneline", "-5"],
                    cwd=repo_path,
                    text=True
                )
                return f"Recent commits:\n{commits}"
        except Exception as e:
            logger.warning(f"  Could not get GitHub context: {e}")
        return "No GitHub context available"
    
    def query_rag(self, query: str, top_k: int = 3) -> str:
        """Query the RAG system"""
        try:
            # Load documents
            documents = self.load_documents(max_docs=10)
            if not documents:
                return "No documents available in RAG bucket."
            
            # Simple RAG: combine documents (production would use embeddings + vector search)
            context = "\n\n---\n\n".join(documents[:top_k])
            
            prompt = f"""You are an AI assistant for Omni-Agents. Use the following context to answer the user's question.

            Context:
            {context}
            
            User Question: {query}
            
            Please provide a helpful, accurate answer based on the context above.
            If the context doesn't contain the answer, say so clearly."""
            
            response = self.model.generate_content(prompt)
            return response.text
            
        except Exception as e:
            logger.error(f"  RAG query failed: {e}")
            return f"RAG query failed: {str(e)}"
    
    def execute(self, query: str) -> Dict[str, Any]:
        """Main agent execution method"""
        try:
            # Determine if this is a RAG query
            rag_keywords = ["document", "knowledge", "rag", "find", "search", "what is", "how do"]
            is_rag_query = any(kw in query.lower() for kw in rag_keywords)
            
            if is_rag_query:
                response = self.query_rag(query)
                source = "rag"
            else:
                # Use model directly
                response = self.model.generate_content(query).text
                source = "model"
            
            return {
                "success": True,
                "response": response,
                "source": source,
                "timestamp": datetime.now().isoformat()
            }
            
        except Exception as e:
            logger.error(f"  Agent execution failed: {e}")
            return {
                "success": False,
                "error": str(e),
                "timestamp": datetime.now().isoformat()
            }
    
    def deploy_agent(self) -> Dict[str, Any]:
        """Deploy the agent to Cloud Run"""
        try:
            import subprocess
            result = subprocess.run(
                ["gcloud", "run", "deploy", "omni-agents",
                 "--source", ".", "--region", self.region,
                 "--platform", "managed", "--allow-unauthenticated",
                 "--memory", "2Gi", "--cpu", "1"],
                cwd=os.path.expanduser("~/Omni-Agents"),
                capture_output=True,
                text=True
            )
            
            if result.returncode == 0:
                return {"success": True, "output": result.stdout}
            else:
                return {"success": False, "error": result.stderr}
        except Exception as e:
            return {"success": False, "error": str(e)}


# CLI entry point
if __name__ == "__main__":
    import sys
    
    agent = OmniAgent()
    
    if len(sys.argv) > 1:
        query = " ".join(sys.argv[1:])
        result = agent.execute(query)
        print(json.dumps(result, indent=2))
    else:
        print("Usage: python omni_agent.py <query>")
        print("Example: python omni_agent.py 'What documents are available?'")
