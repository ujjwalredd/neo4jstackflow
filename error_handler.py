"""Enhanced error analysis system for Neo4j queries with session context."""
import json
import logging
from typing import Dict, Any, Optional, List
import anthropic
from config import settings

logger = logging.getLogger(__name__)

class Neo4jErrorHandler:
    """
    Advanced error analysis system that learns from session history and provides
    intelligent error correction without fallbacks.
    """
    
    def __init__(self):
        if not settings.claude_api_key:
            raise ValueError("Claude API key not provided for error handler")
        self.client = anthropic.Anthropic(api_key=settings.claude_api_key)
        self.model = "claude-3-haiku-20240307"
        self.error_patterns = {}  # Track common error patterns
    
    def analyze_error_with_context(
        self,
        original_query: str,
        error_message: str,
        schema_info: Optional[Dict[str, Any]] = None,
        conversation_history: Optional[List[Dict[str, Any]]] = None,
        retry_count: int = 0
    ) -> Dict[str, Any]:
        """
        Analyze Neo4j error with full session context and learning.
        
        Args:
            original_query: The failed Cypher query
            error_message: Neo4j error message
            schema_info: Current database schema
            conversation_history: Previous queries in this session
            retry_count: Number of retry attempts
            
        Returns:
            Comprehensive error analysis and correction
        """
        logger.info(f"Analyzing Neo4j error with context (retry #{retry_count})")
        
        # Build context from session history
        session_context = ""
        if conversation_history:
            session_context = self._build_session_context(conversation_history)
        
        system_prompt = f"""
        You are an expert Neo4j Cypher query debugger with access to conversation history and learning capabilities.
Your task is to analyze a failed Cypher query and provide:
Detailed error analysis with the specific Neo4j error type.
A corrected Cypher query that addresses the root cause.
Explanation of the correction.
Prevention tips for similar errors.
A confidence level (1–10) in the correction.
Database Schema:
Node Labels: {schema_info.get('labels', []) if schema_info else []}
Relationship Types: {schema_info.get('relationship_types', []) if schema_info else []}
Property Keys: {schema_info.get('property_keys', []) if schema_info else []}
Session Context:
{session_context}
Respond in the following JSON format:
{
  "error_analysis": {
    "error_type": "specific Neo4j error type",
    "root_cause": "detailed explanation of why the error occurred",
    "severity": "low|medium|high",
    "common_pattern": "whether this is a common error pattern"
  },
  "correction": {
    "corrected_query": "the fixed Cypher query",
    "changes_made": "list of specific changes made",
    "reasoning": "why these changes fix the error"
  },
  "learning": {
    "prevention_tips": ["tip1", "tip2", "tip3"],
    "related_concepts": ["concept1", "concept2"],
    "confidence_level": 8
  },
  "session_insights": {
    "similar_errors": "any similar errors from session history",
    "user_patterns": "observed patterns in user queries"
  }
}
        """
        
        user_message = f"""
        Failed Cypher Query:
        ```cypher
        {original_query}
        ```
        
        Neo4j Error Message:
        ```
        {error_message}
        ```
        
        Retry Attempt: #{retry_count}
        
        Please provide comprehensive error analysis and correction.
        """
        
        # Try with retry logic for API overload
        max_retries = 3
        retry_delay = 1
        
        for attempt in range(max_retries):
            try:
                response = self.client.messages.create(
                    model=self.model,
                    max_tokens=2000,
                    system=system_prompt,
                    messages=[{"role": "user", "content": user_message}]
                )
                
                content = response.content[0].text
                # Clean up JSON response
                if content.startswith("```json"):
                    content = content[7:]
                if content.endswith("```"):
                    content = content[:-3]
                content = content.strip()
                
                analysis_result = json.loads(content)
                
                # Store error pattern for learning
                self._record_error_pattern(error_message, analysis_result)
                
                return {
                    "success": True,
                    "error_analysis": analysis_result.get("error_analysis", {}),
                    "correction": analysis_result.get("correction", {}),
                    "learning": analysis_result.get("learning", {}),
                    "session_insights": analysis_result.get("session_insights", {}),
                    "confidence_level": analysis_result.get("learning", {}).get("confidence_level", 5)
                }
                
            except Exception as e:
                error_str = str(e)
                
                # Check if it's a rate limiting error
                if "529" in error_str or "overloaded" in error_str.lower() or "rate limit" in error_str.lower():
                    if attempt < max_retries - 1:
                        logger.warning(f"Claude API overload in error analysis (attempt {attempt + 1}/{max_retries}). Retrying in {retry_delay} seconds...")
                        import time
                        time.sleep(retry_delay)
                        retry_delay *= 2
                        continue
                    else:
                        # Last attempt failed
                        logger.warning("Claude API overload - using fallback error analysis")
                        return self._create_fallback_analysis(original_query, error_message, "API overload")
                else:
                    # Non-rate-limit error
                    if isinstance(e, json.JSONDecodeError):
                        logger.error(f"Failed to parse Claude response as JSON: {e}")
                        return self._create_fallback_analysis(original_query, error_message, str(e))
                    else:
                        logger.error(f"Failed to analyze error with Claude: {e}")
                        return self._create_fallback_analysis(original_query, error_message, str(e))
        
        # Should never reach here
        return self._create_fallback_analysis(original_query, error_message, "Unexpected error in retry logic")
    
    def _build_session_context(self, conversation_history: List[Dict[str, Any]]) -> str:
        """Build context string from conversation history."""
        if not conversation_history:
            return "No previous queries in this session."
        
        context_lines = ["Recent conversation history:"]
        
        for i, query in enumerate(conversation_history[-5:], 1):  # Last 5 queries
            status = "✅" if query.get("success") else "❌"
            context_lines.append(
                f"{i}. {status} Query: {query.get('user_query', 'N/A')[:50]}..."
            )
            if not query.get("success") and query.get("error_message"):
                context_lines.append(f"   Error: {query.get('error_message', 'Unknown')[:100]}...")
        
        return "\n".join(context_lines)
    
    def _record_error_pattern(self, error_message: str, analysis_result: Dict[str, Any]):
        """Record error pattern for learning."""
        error_type = analysis_result.get("error_analysis", {}).get("error_type", "unknown")
        
        if error_type not in self.error_patterns:
            self.error_patterns[error_type] = {
                "count": 0,
                "examples": [],
                "common_fixes": []
            }
        
        self.error_patterns[error_type]["count"] += 1
        
        # Store example (limit to 10)
        if len(self.error_patterns[error_type]["examples"]) < 10:
            self.error_patterns[error_type]["examples"].append({
                "error": error_message[:200],
                "timestamp": "current_session"
            })
    
    def _create_fallback_analysis(self, original_query: str, error_message: str, claude_error: str) -> Dict[str, Any]:
        """Create basic error analysis when Claude fails."""
        return {
            "success": False,
            "error_analysis": {
                "error_type": "Unknown",
                "root_cause": f"Claude analysis failed: {claude_error}",
                "severity": "medium",
                "common_pattern": False
            },
            "correction": {
                "corrected_query": None,
                "changes_made": [],
                "reasoning": "Unable to generate correction due to analysis failure"
            },
            "learning": {
                "prevention_tips": [
                    "Check Cypher syntax carefully",
                    "Verify node labels and relationship types",
                    "Ensure property names are correct"
                ],
                "related_concepts": ["Cypher syntax", "Neo4j basics"],
                "confidence_level": 1
            },
            "session_insights": {
                "similar_errors": "Analysis unavailable",
                "user_patterns": "Analysis unavailable"
            },
            "claude_error": claude_error
        }
    
    def get_error_statistics(self) -> Dict[str, Any]:
        """Get statistics about error patterns encountered."""
        total_errors = sum(pattern["count"] for pattern in self.error_patterns.values())
        
        return {
            "total_error_types": len(self.error_patterns),
            "total_errors": total_errors,
            "error_patterns": self.error_patterns,
            "most_common_errors": sorted(
                self.error_patterns.items(),
                key=lambda x: x[1]["count"],
                reverse=True
            )[:5]
        }

# Global error handler instance (lazy-loaded)
_enhanced_error_analyzer_instance = None

def get_enhanced_error_analyzer():
    """Get the global error analyzer instance (lazy-loaded)."""
    global _enhanced_error_analyzer_instance
    if _enhanced_error_analyzer_instance is None:
        _enhanced_error_analyzer_instance = Neo4jErrorHandler()
    return _enhanced_error_analyzer_instance

# For backward compatibility, create a simple proxy
class _EnhancedErrorAnalyzerProxy:
    def __getattr__(self, name):
        return getattr(get_enhanced_error_analyzer(), name)
    
    def __call__(self, *args, **kwargs):
        return get_enhanced_error_analyzer()(*args, **kwargs)

enhanced_error_analyzer = _EnhancedErrorAnalyzerProxy()