"""Claude API client for natural language to Cypher query conversion."""
import logging
from typing import Dict, List, Any, Optional
import anthropic
from config import settings

logger = logging.getLogger(__name__)

class ClaudeClient:
    """Claude API client for generating Cypher queries from natural language."""
    
    def __init__(self):
        """Initialize Claude client with API key."""
        if not settings.claude_api_key:
            raise ValueError("Claude API key not provided")
        
        self.client = anthropic.Anthropic(api_key=settings.claude_api_key)
        self.model = "claude-3-haiku-20240307"  # Using Claude 3 Haiku
    
    def generate_cypher_query(
        self, 
        natural_language_query: str, 
        schema_info: Optional[Dict[str, Any]] = None,
        sample_data: Optional[Dict[str, Any]] = None,
        conversation_history: Optional[List[Dict[str, str]]] = None
    ) -> Dict[str, Any]:
        """
        Generate Cypher query from natural language using Claude.
        
        Args:
            natural_language_query: The natural language question
            schema_info: Database schema information
            sample_data: Sample data from the database
            conversation_history: Previous conversation context
            
        Returns:
            Dictionary containing the generated Cypher query and metadata
        """
        try:
            # Build context for Claude
            context_parts = []
            
            # Add schema information if available
            if schema_info:
                schema_text = self._format_schema_info(schema_info)
                context_parts.append(f"Database Schema:\n{schema_text}")
            
            # Add sample data if available
            if sample_data and sample_data.get("data"):
                sample_text = self._format_sample_data(sample_data["data"])
                context_parts.append(f"Sample Data:\n{sample_text}")
            
            # Add conversation history if available
            if conversation_history:
                history_text = self._format_conversation_history(conversation_history)
                context_parts.append(f"Previous Conversation:\n{history_text}")
            
            context = "\n\n".join(context_parts)
            
            # Create the prompt for Claude
            prompt = self._create_cypher_prompt(natural_language_query, context)
            
            # Call Claude API with retry logic for rate limiting
            max_retries = 3
            retry_delay = 1  # Start with 1 second
            
            for attempt in range(max_retries):
                try:
                    response = self.client.messages.create(
                        model=self.model,
                        max_tokens=2000,
                        temperature=0.1,  # Low temperature for consistent query generation
                        messages=[
                            {"role": "user", "content": prompt}
                        ]
                    )
                    
                    response_text = response.content[0].text
                    
                    # Parse the response to extract Cypher query
                    cypher_query = self._extract_cypher_query(response_text)
                    
                    return {
                        "success": True,
                        "cypher_query": cypher_query,
                        "raw_response": response_text,
                        "natural_language_query": natural_language_query
                    }
                    
                except Exception as e:
                    error_str = str(e)
                    
                    # Check if it's a rate limiting error (529 or overload)
                    if "529" in error_str or "overloaded" in error_str.lower() or "rate limit" in error_str.lower():
                        if attempt < max_retries - 1:  # Not the last attempt
                            logger.warning(f"Claude API overload detected (attempt {attempt + 1}/{max_retries}). Retrying in {retry_delay} seconds...")
                            import time
                            time.sleep(retry_delay)
                            retry_delay *= 2  # Exponential backoff
                            continue
                        else:
                            # Last attempt failed
                            return {
                                "success": False,
                                "error": "Claude API is currently overloaded. Please try again in a few moments.",
                                "error_type": "api_overload",
                                "natural_language_query": natural_language_query
                            }
                    else:
                        # Non-rate-limit error, don't retry
                        logger.error(f"Error generating Cypher query: {e}")
                        return {
                            "success": False,
                            "error": str(e),
                            "error_type": "api_error",
                            "natural_language_query": natural_language_query
                        }
            
            # Should never reach here, but just in case
            return {
                "success": False,
                "error": "Unexpected error in retry logic",
                "error_type": "unknown",
                "natural_language_query": natural_language_query
            }
            
        except Exception as e:
            logger.error(f"Unexpected error in generate_cypher_query: {e}")
            return {
                "success": False,
                "error": str(e),
                "error_type": "unexpected",
                "natural_language_query": natural_language_query
            }
    
    def _format_schema_info(self, schema_info: Dict[str, Any]) -> str:
        """Format schema information for Claude."""
        labels = schema_info.get("labels", [])
        rel_types = schema_info.get("relationship_types", [])
        prop_keys = schema_info.get("property_keys", [])
        
        schema_text = "Available Node Labels:\n"
        schema_text += "- " + "\n- ".join(labels) if labels else "- None found"
        
        schema_text += "\n\nAvailable Relationship Types:\n"
        schema_text += "- " + "\n- ".join(rel_types) if rel_types else "- None found"
        
        schema_text += "\n\nAvailable Property Keys:\n"
        schema_text += "- " + "\n- ".join(prop_keys) if prop_keys else "- None found"
        
        return schema_text
    
    def _format_sample_data(self, sample_data: List[Dict[str, Any]]) -> str:
        """Format sample data for Claude."""
        if not sample_data:
            return "No sample data available"
        
        formatted_data = []
        for i, record in enumerate(sample_data[:3]):  # Limit to 3 samples
            node = record.get("n", {})
            formatted_data.append(f"Sample {i+1}: {dict(node)}")
        
        return "\n".join(formatted_data)
    
    def _format_conversation_history(self, history: List[Dict[str, str]]) -> str:
        """Format conversation history for Claude."""
        formatted_history = []
        for entry in history[-3:]:  # Keep last 3 exchanges
            formatted_history.append(f"User: {entry.get('user', '')}")
            formatted_history.append(f"Assistant: {entry.get('assistant', '')}")
        
        return "\n".join(formatted_history)
    
    def _create_cypher_prompt(self, natural_language_query: str, context: str = "") -> str:
        """Create the prompt for Claude to generate Cypher queries."""
        prompt = f"""You are an expert in Neo4j Cypher queries. Your role is to translate natural language questions into precise and optimized Cypher queries.

{context}

Instructions:
1. Carefully analyze the natural language question.
2. Use the provided schema and sample data to infer the database structure.
3. Generate a valid Cypher query that correctly answers the question.
4. Follow Neo4j best practices (e.g., use MATCH, WHERE, RETURN appropriately).
5. If the question is ambiguous, make reasonable assumptions consistent with the schema.
6. For requests about the schema structure, use: CALL db.schema.visualization()
7. Output only the Cypher query. Do not include explanations, comments, or extra text.

Natural Language Question: {natural_language_query}

Cypher Query:"""
        
        return prompt
    
    def _extract_cypher_query(self, response_text: str) -> str:
        """Extract Cypher query from Claude's response."""
        # Look for code blocks first
        if "```" in response_text:
            lines = response_text.split("\n")
            in_code_block = False
            query_lines = []
            
            for line in lines:
                if line.strip().startswith("```"):
                    in_code_block = not in_code_block
                    continue
                
                if in_code_block:
                    query_lines.append(line)
            
            if query_lines:
                return "\n".join(query_lines).strip()
        
        # If no code block, return the entire response (assuming it's just the query)
        return response_text.strip()
    
    def explain_query_result(
        self, 
        natural_language_query: str, 
        cypher_query: str, 
        query_result: Dict[str, Any]
    ) -> str:
        """
        Generate a natural language explanation of query results.
        
        Args:
            natural_language_query: Original user question
            cypher_query: The Cypher query that was executed
            query_result: The result from executing the query
            
        Returns:
            Natural language explanation of the results
        """
        try:
            if not query_result.get("success"):
                return f"I encountered an error while executing the query: {query_result.get('error', 'Unknown error')}"
            
            data = query_result.get("data", [])
            count = query_result.get("count", 0)
            
            if count == 0:
                return f"No results found for your question: '{natural_language_query}'"
            
            # Create explanation prompt
            explanation_prompt = f"""Explain the following Neo4j query results in natural language:

Original Question: {natural_language_query}
Cypher Query: {cypher_query}
Number of Results: {count}

Results (first 5 items):
{str(data[:5])}

Provide a clear, concise explanation of what these results mean in the context of the original question."""

            # Call Claude API with retry logic for rate limiting
            max_retries = 3
            retry_delay = 1
            
            for attempt in range(max_retries):
                try:
                    response = self.client.messages.create(
                        model=self.model,
                        max_tokens=1000,
                        temperature=0.3,
                        messages=[
                            {"role": "user", "content": explanation_prompt}
                        ]
                    )
                    
                    return response.content[0].text
                    
                except Exception as e:
                    error_str = str(e)
                    
                    # Check if it's a rate limiting error
                    if "529" in error_str or "overloaded" in error_str.lower() or "rate limit" in error_str.lower():
                        if attempt < max_retries - 1:
                            logger.warning(f"Claude API overload in explanation (attempt {attempt + 1}/{max_retries}). Retrying in {retry_delay} seconds...")
                            import time
                            time.sleep(retry_delay)
                            retry_delay *= 2
                            continue
                        else:
                            # Last attempt failed
                            return f"Query executed successfully and returned {count} results. The AI explanation service is temporarily overloaded, but your query worked correctly."
                    else:
                        # Non-rate-limit error
                        logger.error(f"Failed to generate explanation: {e}")
                        return f"Query executed successfully and returned {count} results, but I couldn't generate a detailed explanation due to an API error."
            
            # Fallback
            return f"Query executed successfully and returned {count} results, but I couldn't generate a detailed explanation."
            
        except Exception as e:
            logger.error(f"Unexpected error in explain_query_result: {e}")
            return f"Query executed successfully and returned {count} results, but I couldn't generate a detailed explanation."

# Global client instance (lazy-loaded)
_claude_client_instance = None

def get_claude_client():
    """Get the global Claude client instance (lazy-loaded)."""
    global _claude_client_instance
    if _claude_client_instance is None:
        _claude_client_instance = ClaudeClient()
    return _claude_client_instance

# For backward compatibility, create a simple proxy
class _ClaudeClientProxy:
    def __getattr__(self, name):
        return getattr(get_claude_client(), name)
    
    def __call__(self, *args, **kwargs):
        return get_claude_client()(*args, **kwargs)

claude_client = _ClaudeClientProxy()
