"""Enhanced AI agent with session management and advanced error handling."""
import logging
from typing import Dict, List, Any, Optional
from datetime import datetime
from neo4j_client import neo4j_client
from claude_client import claude_client
from error_handler import enhanced_error_analyzer
from config import validate_config

logger = logging.getLogger(__name__)

class Neo4jAIAgent:
    """AI Agent with conversation history and advanced error handling."""
    
    def __init__(self):
        """Initialize the AI agent."""
        validate_config()
        self.conversation_history: List[Dict[str, str]] = []
        self.schema_cache: Optional[Dict[str, Any]] = None
        self.schema_cache_time: Optional[datetime] = None
        self.cache_duration_minutes = 30  # Cache schema for 30 minutes
        self.max_retries = 3  # Maximum number of retry attempts
        self.max_history = 20  # Keep last 20 conversation exchanges
        
        logger.info("AI Agent initialized with conversation history")
    
    def process_query(self, natural_language_query: str) -> Dict[str, Any]:
        """
        Process a natural language query with conversation history and error handling.
        
        Args:
            natural_language_query: The user's question in natural language
            
        Returns:
            Dictionary containing query results, explanation, and metadata
        """
        start_time = datetime.now()
        
        try:
            logger.info(f"Processing query with conversation context: {natural_language_query}")
            
            # Get schema information (with caching)
            schema_info = self._get_schema_info()
            
            # Get sample data for context
            sample_data = neo4j_client.get_sample_data(limit=3)
            
            retry_count = 0
            current_query = ""
            all_attempts = []
            final_explanation = ""
            
            while retry_count <= self.max_retries:
                try:
                    if retry_count == 0:
                        # First attempt - generate initial query with conversation history
                        logger.info("Generating initial Cypher query with conversation context...")
                        claude_response = claude_client.generate_cypher_query(
                            natural_language_query=natural_language_query,
                            schema_info=schema_info,
                            sample_data=sample_data,
                            conversation_history=self.conversation_history[-10:]  # Last 10 exchanges
                        )
                        
                        if not claude_response["success"]:
                            return {
                                "success": False,
                                "error": f"Failed to generate Cypher query: {claude_response.get('error', 'Unknown error')}",
                                "natural_language_query": natural_language_query
                            }
                        
                        current_query = claude_response["cypher_query"]
                        logger.info(f"Generated Cypher query: {current_query}")
                    
                    # Execute the query
                    logger.info(f"Executing query (attempt #{retry_count + 1})...")
                    query_result = neo4j_client.execute_query(current_query)
                    
                    if query_result["success"]:
                        # Query succeeded!
                        execution_time = (datetime.now() - start_time).total_seconds() * 1000
                        logger.info(f"Query executed successfully on attempt #{retry_count + 1}")
                        
                        # Generate explanation
                        final_explanation = claude_client.explain_query_result(
                            natural_language_query=natural_language_query,
                            cypher_query=current_query,
                            query_result=query_result
                        )
                        
                        # Update conversation history for next queries
                        self.conversation_history.append({
                            "user": natural_language_query,
                            "assistant": final_explanation,
                            "cypher_query": current_query,
                            "timestamp": datetime.now().isoformat(),
                            "retry_count": retry_count,
                            "success": True
                        })
                        
                        # Keep only last exchanges to manage memory
                        if len(self.conversation_history) > self.max_history:
                            self.conversation_history = self.conversation_history[-self.max_history:]
                        
                        return {
                            "success": True,
                            "natural_language_query": natural_language_query,
                            "cypher_query": current_query,
                            "query_result": query_result,
                            "explanation": final_explanation,
                            "retry_count": retry_count,
                            "all_attempts": all_attempts,
                            "raw_output": query_result.get("raw_output", ""),
                            "execution_time_ms": int(execution_time)
                        }
                    else:
                        # Query failed - analyze the error
                        logger.warning(f"Query failed on attempt #{retry_count + 1}: {query_result.get('error', 'Unknown error')}")
                        
                        # Record this attempt
                        attempt_info = {
                            "attempt": retry_count + 1,
                            "query": current_query,
                            "error": query_result.get("error", "Unknown error"),
                            "error_details": query_result.get("error_details", {}),
                            "raw_output": query_result.get("raw_output", "")
                        }
                        all_attempts.append(attempt_info)
                        
                        if retry_count >= self.max_retries:
                            # Max retries reached
                            execution_time = (datetime.now() - start_time).total_seconds() * 1000
                            
                            # Add failed query to conversation history
                            self.conversation_history.append({
                                "user": natural_language_query,
                                "assistant": f"Query failed after {self.max_retries} attempts. Last error: {query_result.get('error', 'Unknown error')}",
                                "cypher_query": current_query,
                                "timestamp": datetime.now().isoformat(),
                                "retry_count": retry_count,
                                "success": False,
                                "error": query_result.get("error", "Unknown error")
                            })
                            
                            logger.error(f"Max retries ({self.max_retries}) reached. Query failed.")
                            
                            return {
                                "success": False,
                                "error": f"Query failed after {self.max_retries} attempts. Last error: {query_result.get('error', 'Unknown error')}",
                                "natural_language_query": natural_language_query,
                                "all_attempts": all_attempts,
                                "final_error": query_result.get("error", "Unknown error"),
                                "raw_output": query_result.get("raw_output", ""),
                                "execution_time_ms": int(execution_time)
                            }
                        
                        # Analyze error with conversation context
                        logger.info(f"Analyzing error with conversation context for retry #{retry_count + 1}...")
                        error_analysis = enhanced_error_analyzer.analyze_error_with_context(
                            original_query=current_query,
                            error_message=query_result.get("error", "Unknown error"),
                            schema_info=schema_info,
                            conversation_history=self.conversation_history[-5:],  # Last 5 exchanges
                            retry_count=retry_count + 1
                        )
                        
                        if error_analysis["success"] and error_analysis.get("correction", {}).get("corrected_query"):
                            # Use the corrected query for next attempt
                            current_query = error_analysis["correction"]["corrected_query"]
                            logger.info(f"Enhanced error analysis provided corrected query: {current_query}")
                            
                            # Add enhanced error analysis to attempt info
                            attempt_info["error_analysis"] = error_analysis["error_analysis"]
                            attempt_info["correction"] = error_analysis["correction"]
                            attempt_info["learning"] = error_analysis["learning"]
                            attempt_info["corrected_query"] = current_query
                        else:
                            # Generate new query with error context
                            logger.info("Generating new query with enhanced error context...")
                            error_context = f"Previous query failed: {query_result.get('error', 'Unknown error')}. Error analysis: {error_analysis.get('error_analysis', {}).get('root_cause', 'No analysis available')}"
                            
                            new_claude_response = claude_client.generate_cypher_query(
                                natural_language_query=f"{natural_language_query}. Note: {error_context}",
                                schema_info=schema_info,
                                sample_data=sample_data,
                                conversation_history=self.conversation_history[-5:]  # Last 5 exchanges
                            )
                            
                            if new_claude_response["success"]:
                                current_query = new_claude_response["cypher_query"]
                                logger.info(f"Generated new query with enhanced error context: {current_query}")
                            else:
                                # Record final failure
                                execution_time = (datetime.now() - start_time).total_seconds() * 1000
                                
                                logger.error("Failed to generate new query with enhanced error context")
                                return {
                                    "success": False,
                                    "error": f"Failed to generate corrected query. Original error: {query_result.get('error', 'Unknown error')}",
                                    "natural_language_query": natural_language_query,
                                    "all_attempts": all_attempts,
                                    "error_analysis": error_analysis.get("error_analysis", {}),
                                    "execution_time_ms": int(execution_time)
                                }
                        
                        retry_count += 1
                        
                except Exception as e:
                    logger.error(f"Unexpected error during query processing (attempt #{retry_count + 1}): {e}")
                    attempt_info = {
                        "attempt": retry_count + 1,
                        "query": current_query,
                        "error": str(e),
                        "error_type": "unexpected_error"
                    }
                    all_attempts.append(attempt_info)
                    
                    if retry_count >= self.max_retries:
                        execution_time = (datetime.now() - start_time).total_seconds() * 1000
                        
                        return {
                            "success": False,
                            "error": f"Unexpected error after {self.max_retries} attempts: {str(e)}",
                            "natural_language_query": natural_language_query,
                            "all_attempts": all_attempts,
                            "execution_time_ms": int(execution_time)
                        }
                    
                    retry_count += 1
            
        except Exception as e:
            logger.error(f"Error processing query: {e}")
            
            return {
                "success": False,
                "error": str(e),
                "natural_language_query": natural_language_query
            }
    
    def get_conversation_history(self) -> List[Dict[str, Any]]:
        """Get current conversation history."""
        return self.conversation_history
    
    def clear_conversation_history(self):
        """Clear conversation history."""
        self.conversation_history = []
        logger.info("Conversation history cleared")
    
    def get_conversation_statistics(self) -> Dict[str, Any]:
        """Get conversation statistics."""
        total_queries = len(self.conversation_history)
        successful_queries = sum(1 for entry in self.conversation_history if entry.get("success", False))
        failed_queries = total_queries - successful_queries
        
        return {
            "total_queries": total_queries,
            "successful_queries": successful_queries,
            "failed_queries": failed_queries,
            "success_rate": (successful_queries / total_queries * 100) if total_queries > 0 else 0,
            "recent_queries": self.conversation_history[-5:] if self.conversation_history else []
        }
    
    def _get_schema_info(self) -> Dict[str, Any]:
        """Get schema information with caching."""
        now = datetime.now()
        
        # Check if we have cached schema and it's still fresh
        if (self.schema_cache and 
            self.schema_cache_time and 
            (now - self.schema_cache_time).total_seconds() < self.cache_duration_minutes * 60):
            logger.debug("Using cached schema information")
            return self.schema_cache
        
        # Fetch fresh schema information
        logger.info("Fetching fresh schema information")
        schema_info = neo4j_client.get_schema()
        
        # Update cache
        self.schema_cache = schema_info
        self.schema_cache_time = now
        
        return schema_info
    
    def close(self):
        """Close database connections and cleanup."""
        # Close Neo4j connection
        neo4j_client.close()
        logger.info("AI Agent closed")
    
    def get_database_info(self) -> Dict[str, Any]:
        """
        Get comprehensive database information.
        
        Returns:
            Dictionary containing connection status, schema, and sample data
        """
        try:
            logger.info("Getting database information")
            
            # Test connection
            try:
                from config import settings
                with neo4j_client.driver.session(database=settings.neo4j_database) as session:
                    session.run("RETURN 1")
                connection_status = "connected"
                error = None
            except Exception as e:
                connection_status = "error"
                error = str(e)
                return {
                    "connection_status": connection_status,
                    "error": error,
                    "schema": {"labels": [], "relationship_types": [], "property_keys": []},
                    "sample_data": []
                }
            
            # Get schema information
            schema = self._get_schema_info()
            
            # Get sample data
            sample_data = neo4j_client.get_sample_data(limit=5)
            
            return {
                "connection_status": connection_status,
                "schema": schema,
                "sample_data": sample_data.get("data", []) if sample_data.get("success") else []
            }
            
        except Exception as e:
            logger.error(f"Error getting database info: {e}")
            return {
                "connection_status": "error",
                "error": str(e),
                "schema": {"labels": [], "relationship_types": [], "property_keys": []},
                "sample_data": []
            }
    
    def get_conversation_history(self) -> List[Dict[str, Any]]:
        """
        Get conversation history from current session.
        
        Returns:
            List of conversation entries
        """
        return self.conversation_history
    
    def get_visual_schema_diagram(self) -> Dict[str, Any]:
        """
        Get visual schema diagram with session context.
        
        Returns:
            Dictionary containing visual schema diagram and terminal output
        """
        try:
            logger.info("Getting visual schema diagram with session context")
            from graphviz_schema import graphviz_schema_generator
            result = graphviz_schema_generator.get_visual_schema()
            return result
        except Exception as e:
            logger.error(f"Error getting visual schema diagram: {e}")
            return {
                "success": False,
                "error": str(e),
                "raw_output": f"ERROR: {str(e)}"
            }

# Global enhanced AI agent (lazy-loaded)
_ai_agent_instance = None

def get_ai_agent():
    """Get the global AI agent instance (lazy-loaded)."""
    global _ai_agent_instance
    if _ai_agent_instance is None:
        _ai_agent_instance = Neo4jAIAgent()
    return _ai_agent_instance

# For backward compatibility, create a simple proxy
class _AIAgentProxy:
    def __getattr__(self, name):
        return getattr(get_ai_agent(), name)
    
    def __call__(self, *args, **kwargs):
        return get_ai_agent()(*args, **kwargs)

ai_agent = _AIAgentProxy()