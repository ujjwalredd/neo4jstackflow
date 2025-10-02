"""Configuration management for the Neo4j AI Agent."""
import os
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

class Settings:
    """Application settings loaded from environment variables."""
    
    # Claude API Configuration
    claude_api_key: str = os.getenv("CLAUDE_API_KEY", "")
    
    # Neo4j Configuration
    neo4j_uri: str = os.getenv("NEO4J_URI", "bolt://localhost:7687")
    neo4j_username: str = os.getenv("NEO4J_USERNAME", "neo4j")
    neo4j_password: str = os.getenv("NEO4J_PASSWORD", "")
    neo4j_database: str = os.getenv("NEO4J_DATABASE", "neo4j")
    

# Global settings instance
settings = Settings()

def validate_config():
    """Validate that all required configuration is present."""
    missing_configs = []
    
    if not settings.claude_api_key:
        missing_configs.append("CLAUDE_API_KEY")
    
    # Neo4j password is optional - some instances don't require authentication
    
    if missing_configs:
        raise ValueError(f"Missing required configuration: {', '.join(missing_configs)}")
    
    return True
