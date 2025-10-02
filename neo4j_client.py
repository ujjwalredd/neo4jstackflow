"""Neo4j database client for executing Cypher queries."""
import logging
from typing import Dict, List, Any, Optional
from neo4j import GraphDatabase, Driver
from config import settings

logger = logging.getLogger(__name__)

class Neo4jClient:
    """Neo4j database client wrapper."""
    
    def __init__(self):
        """Initialize Neo4j client with configuration."""
        self.driver: Optional[Driver] = None
        self._connect()
    
    def _connect(self):
        """Establish connection to Neo4j database."""
        try:
            # Handle authentication - if no password provided, try without auth
            if settings.neo4j_password:
                self.driver = GraphDatabase.driver(
                    settings.neo4j_uri,
                    auth=(settings.neo4j_username, settings.neo4j_password)
                )
            else:
                # Try without authentication first
                self.driver = GraphDatabase.driver(settings.neo4j_uri)
            # Test connection
            with self.driver.session(database=settings.neo4j_database) as session:
                session.run("RETURN 1")
            logger.info(f"Connected to Neo4j at {settings.neo4j_uri}")
        except Exception as e:
            logger.error(f"Failed to connect to Neo4j: {e}")
            raise
    
    def execute_query(self, cypher_query: str, parameters: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """
        Execute a Cypher query and return results with detailed terminal output.
        
        Args:
            cypher_query: The Cypher query to execute
            parameters: Optional parameters for the query
            
        Returns:
            Dictionary containing query results and metadata
        """
        if not self.driver:
            raise ConnectionError("Neo4j driver not initialized")
        
        try:
            with self.driver.session(database=settings.neo4j_database) as session:
                # Execute the query
                result = session.run(cypher_query, parameters or {})
                
                # Convert result to list of records with detailed info
                records = []
                summary_info = {}
                
                for record in result:
                    records.append(dict(record))
                
                # Get query summary information
                try:
                    summary = result.consume()
                    summary_info = {
                        "query_type": summary.query_type,
                        "counters": dict(summary.counters),
                        "result_available_after": summary.result_available_after,
                        "result_consumed_after": summary.result_consumed_after,
                        "database": summary.database,
                        "server_info": {
                            "address": summary.server_info.address,
                            "version": summary.server_info.version
                        }
                    }
                except:
                    summary_info = {"note": "Summary information not available"}
                
                return {
                    "success": True,
                    "data": records,
                    "count": len(records),
                    "query": cypher_query,
                    "parameters": parameters or {},
                    "summary": summary_info,
                    "raw_output": f"Query executed successfully. Returned {len(records)} records."
                }
                
        except Exception as e:
            error_details = {
                "error_type": type(e).__name__,
                "error_message": str(e),
                "error_code": getattr(e, 'code', 'Unknown')
            }
            
            logger.error(f"Query execution failed: {e}")
            return {
                "success": False,
                "error": str(e),
                "error_details": error_details,
                "query": cypher_query,
                "parameters": parameters or {},
                "data": [],
                "raw_output": f"ERROR: {str(e)}"
            }
    
    def get_schema(self) -> Dict[str, Any]:
        """Get database schema information."""
        try:
            # Get node labels
            labels_query = "CALL db.labels()"
            labels_result = self.execute_query(labels_query)
            
            # Get relationship types
            rel_types_query = "CALL db.relationshipTypes()"
            rel_types_result = self.execute_query(rel_types_query)
            
            # Get property keys
            prop_keys_query = "CALL db.propertyKeys()"
            prop_keys_result = self.execute_query(prop_keys_query)
            
            return {
                "labels": [record["label"] for record in labels_result["data"]] if labels_result["success"] else [],
                "relationship_types": [record["relationshipType"] for record in rel_types_result["data"]] if rel_types_result["success"] else [],
                "property_keys": [record["propertyKey"] for record in prop_keys_result["data"]] if prop_keys_result["success"] else []
            }
        except Exception as e:
            logger.error(f"Failed to get schema: {e}")
            return {"labels": [], "relationship_types": [], "property_keys": []}
    
    def get_schema_diagram(self) -> Dict[str, Any]:
        """Get Neo4j schema diagram using db.schema.visualization() or alternative methods."""
        try:
            # Try Neo4j's built-in schema visualization (if available)
            schema_query = "CALL db.schema.visualization()"
            schema_result = self.execute_query(schema_query)
            
            if schema_result["success"] and schema_result["data"]:
                return {
                    "success": True,
                    "schema_data": schema_result["data"],
                    "method": "db.schema.visualization()",
                    "raw_output": schema_result.get("raw_output", "")
                }
            
            # Fallback: Create a custom schema diagram query
            fallback_query = """
            MATCH (n)
            WITH labels(n) as nodeLabels, count(n) as nodeCount
            UNWIND nodeLabels as label
            WITH label, sum(nodeCount) as totalNodes
            RETURN label, totalNodes
            ORDER BY totalNodes DESC
            """
            
            fallback_result = self.execute_query(fallback_query)
            
            # Get relationship patterns
            rel_patterns_query = """
            MATCH (a)-[r]->(b)
            RETURN DISTINCT labels(a) as fromLabels, type(r) as relationshipType, labels(b) as toLabels, count(r) as count
            ORDER BY count DESC
            LIMIT 20
            """
            
            rel_patterns_result = self.execute_query(rel_patterns_query)
            
            return {
                "success": True,
                "schema_data": {
                    "nodes": fallback_result["data"] if fallback_result["success"] else [],
                    "relationships": rel_patterns_result["data"] if rel_patterns_result["success"] else []
                },
                "method": "custom_schema_query",
                "raw_output": f"Schema analysis: {fallback_result.get('raw_output', '')} | Relationship patterns: {rel_patterns_result.get('raw_output', '')}"
            }
            
        except Exception as e:
            logger.error(f"Failed to get schema diagram: {e}")
            return {
                "success": False,
                "error": str(e),
                "raw_output": f"ERROR: {str(e)}"
            }
    
    def get_sample_data(self, label: str = None, limit: int = 5) -> Dict[str, Any]:
        """Get sample data from the database."""
        try:
            if label:
                query = f"MATCH (n:{label}) RETURN n LIMIT {limit}"
            else:
                query = f"MATCH (n) RETURN n LIMIT {limit}"
            
            return self.execute_query(query)
        except Exception as e:
            logger.error(f"Failed to get sample data: {e}")
            return {"success": False, "error": str(e), "data": []}
    
    def close(self):
        """Close the database connection."""
        if self.driver:
            self.driver.close()
            logger.info("Neo4j connection closed")

# Global client instance (lazy-loaded)
_neo4j_client_instance = None

def get_neo4j_client():
    """Get the global Neo4j client instance (lazy-loaded)."""
    global _neo4j_client_instance
    if _neo4j_client_instance is None:
        _neo4j_client_instance = Neo4jClient()
    return _neo4j_client_instance

# For backward compatibility, create a simple proxy
class _Neo4jClientProxy:
    def __getattr__(self, name):
        return getattr(get_neo4j_client(), name)
    
    def __call__(self, *args, **kwargs):
        return get_neo4j_client()(*args, **kwargs)

neo4j_client = _Neo4jClientProxy()
