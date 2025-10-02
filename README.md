# 🧠 Neo4j AI Agent with Enhanced Session Management & Advanced Error Handling

<<<<<<< HEAD
A powerful AI agent that converts natural language queries into Neo4j Cypher queries and executes them with intelligent error handling, professional GraphViz visualizations, and comprehensive schema diagrams. [Link: https://www.kaggle.com/datasets/stackoverflow/stackoverflow]
=======
A powerful AI agent that converts natural language queries into Neo4j Cypher queries with enterprise-grade session management, advanced error handling, professional GraphViz visualizations, and comprehensive schema diagrams.
>>>>>>> fixed bugs and improved

## ✨ Features

### 🎯 Core Functionality
- **Natural Language Processing**: Ask questions about your Neo4j database in plain English
- **Intelligent Cypher Generation**: AI-powered conversion of questions to Cypher queries using Claude 3 Haiku
- **Advanced Error Handling**: No-fallback intelligent error analysis with session context learning
- **Enterprise Session Management**: Complete conversation tracking with persistent storage
- **Professional GraphViz Visualizations**: High-quality schema diagrams in multiple formats
- **Conversational Interface**: Maintains full context across multiple sessions

### 🧠 Enhanced AI Features
- **Context-Aware Processing**: Every query considers full conversation history
- **Learning Error Patterns**: AI learns from past errors to improve future corrections
- **Session Analytics**: Track performance, success rates, and user patterns
- **Persistent Memory**: Remembers everything across application restarts
- **Intelligent Retry Logic**: Advanced error correction without fallbacks
- **User Pattern Recognition**: Learns from your query patterns and preferences

### 🎨 Visual Schema Features
- **GraphViz Integration**: Professional graph visualizations with color-coded nodes and relationships
- **Multiple Output Formats**: PNG, SVG, PDF, and DOT source files
- **Interactive HTML Diagrams**: Browser-based visualizations with styling and export options
- **Real-time Statistics**: Live counts of nodes, relationships, and patterns
- **Smart Detection**: Automatically detects schema visualization requests

### 🔧 Technical Features
- **Claude API Integration**: Uses Claude 3 Haiku for natural language processing
- **Neo4j Connectivity**: Direct connection to your Neo4j database
- **Schema Caching**: Intelligent caching for improved performance
- **Rich Terminal Output**: Colorful, formatted results with emojis and borders
- **JSON Serialization**: Proper handling of Neo4j objects for session storage
- **Cross-Session Learning**: Error patterns learned across all sessions

## 🚀 Quick Start

### Prerequisites
- Python 3.8+
- Neo4j database (local or remote)
- Claude API key
- GraphViz system package (for visualizations)

### Installation

1. **Clone or download the project**
2. **Install Python dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

3. **Install GraphViz system package**:
   ```bash
   # macOS
   brew install graphviz
   
   # Ubuntu/Debian
   sudo apt-get install graphviz
   
   # Windows (using Chocolatey)
   choco install graphviz
   ```

4. **Configure environment**:
   ```bash
   cp env.example .env
   # Edit .env with your configuration
   ```

5. **Set up your environment variables** in `.env`:
   ```env
   # Claude API Configuration
   CLAUDE_API_KEY=your_claude_api_key_here

   # Neo4j Configuration
   NEO4J_URI=bolt://localhost:7687
   NEO4J_USERNAME=neo4j
   NEO4J_PASSWORD=your_password_here
   NEO4J_DATABASE=neo4j
   ```

## 📖 Usage

### Command Line Interface

#### Interactive Mode
```bash
python3 main.py interactive
```
Start an interactive session where you can ask multiple questions with full session context.

#### Single Query
```bash
python3 main.py query "Show me all users with more than 10 posts"
```

#### Visual Schema Diagram
```bash
python3 main.py schema
```
Generate professional GraphViz schema diagrams of your database.

#### Session Management
```bash
python3 main.py sessions
```
View session history, current session details, and error patterns.

#### Session Statistics
```bash
python3 main.py stats
```
Show detailed analytics including success rates and error analysis.

#### Direct Cypher Execution
```bash
python3 main.py cypher "MATCH (u:User) RETURN u LIMIT 5"
```

### Example Queries

#### Data Analysis
```bash
python3 main.py query "Find the top 5 most active users"
python3 main.py query "Show me posts from last week"
python3 main.py query "Which users have the most comments?"
python3 main.py query "What are the most popular tags?"
```

#### Schema Exploration
```bash
python3 main.py query "Show me the visual schema diagram"
python3 main.py query "Generate a GraphViz diagram of my database"
python3 main.py query "Display the database diagram"
python3 main.py query "What are all the node types in my database?"
```

#### Complex Queries
```bash
python3 main.py query "Find users who posted questions that got more than 10 upvotes"
python3 main.py query "Show me the relationship between posts and comments"
python3 main.py query "What are the most common tags used?"
```

## 🧠 Enhanced Session Management

### Session Features
- **Persistent Storage**: All sessions saved to disk with JSON serialization
- **Cross-Session Learning**: Error patterns learned across all sessions
- **Conversation Context**: Full history sent to AI for every new query
- **Auto-Save**: Sessions automatically saved after each interaction
- **Session Analytics**: Track performance and patterns over time

### Session Commands
```bash
# View session management interface
python3 main.py sessions

# Show detailed session statistics
python3 main.py stats

# View conversation history (in interactive mode)
history

# Clear conversation history (in interactive mode)
clear
```

### Session Data Structure
Each session tracks:
- **Query History**: All queries with results and errors
- **Success Rates**: Performance metrics over time
- **Error Patterns**: Learned error types and corrections
- **User Patterns**: Observed query patterns and preferences
- **Schema Cache**: Cached database schema for performance

## 🔄 Advanced Error Handling System

### Intelligent Error Analysis
1. **Context-Aware Analysis**: Uses full session history for error correction
2. **Learning from History**: Learns from similar errors in past sessions
3. **Pattern Recognition**: Identifies common error patterns and user habits
4. **Confidence Scoring**: AI provides confidence levels for corrections
5. **Prevention Tips**: Proactive suggestions to avoid similar errors

### Error Handling Features
- **No Fallbacks**: Pure intelligent error handling without fallback mechanisms
- **Session Context**: Every error analysis includes conversation history
- **Learning System**: Gets smarter with each session and error encountered
- **Pattern Tracking**: Records and learns from error patterns across sessions
- **User Insights**: Analyzes user query patterns for better error prevention

### Error Types Handled
- Syntax errors in Cypher queries
- Semantic errors (wrong property names, relationships)
- Database connection issues
- Query timeout problems
- Permission/authentication errors
- Schema-related errors

## 🎨 Visual Schema Diagrams

The AI agent automatically detects schema-related requests and generates professional visual diagrams:

### GraphViz Output Formats
- **PNG**: High-quality raster images for presentations and documents
- **SVG**: Scalable vector graphics for web and print
- **PDF**: Print-ready documents for documentation
- **DOT**: Source GraphViz files for custom editing

### Features
- **Color-coded Nodes**: Different colors for each entity type
- **Relationship Visualization**: Diamond-shaped relationship nodes
- **Node Counts**: Shows actual data counts for each entity
- **Clustered Layout**: Organized into logical groups
- **Edge Thickness**: Relationship strength based on data counts

### Automatic Detection
The system automatically detects when you ask for:
- "visual schema diagram"
- "database diagram" 
- "schema visualization"
- "GraphViz diagram"
- "show schema"

## 🔧 Configuration

### Environment Variables

| Variable | Description | Default |
|----------|-------------|---------|
| `CLAUDE_API_KEY` | Your Claude API key | Required |
| `NEO4J_URI` | Neo4j connection URI | `bolt://localhost:7687` |
| `NEO4J_USERNAME` | Neo4j username | `neo4j` |
| `NEO4J_PASSWORD` | Neo4j password | Optional |
| `NEO4J_DATABASE` | Neo4j database name | `neo4j` |

### Neo4j Connection
- Supports both local and remote Neo4j instances
- Works with or without authentication
- Compatible with Neo4j Community and Enterprise editions

## 🛠️ Architecture

### Core Components

```
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│   Main CLI      │    │   AI Agent      │    │  Claude Client  │
│   (main.py)     │◄──►│  (ai_agent.py)  │◄──►│(claude_client.py)│
└─────────────────┘    └─────────────────┘    └─────────────────┘
         │                       │                       │
         │                       ▼                       │
         │              ┌─────────────────┐              │
         │              │ Enhanced Error  │              │
         │              │  Handler        │              │
         │              │(error_handler.py)│             │
         │              └─────────────────┘              │
         │                       │                       │
         ▼                       ▼                       ▼
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│ Session Manager │    │  Neo4j Client   │    │  Config Mgmt    │
│(session_manager.py)│    │(neo4j_client.py)│    │   (config.py)   │
└─────────────────┘    └─────────────────┘    └─────────────────┘
         │                       │
         ▼                       │
┌─────────────────┐              │
│ GraphViz Schema │              │
│(graphviz_schema.py)│           │
└─────────────────┘              │
         │                       │
         ▼                       │
┌─────────────────┐              │
│ Schema Capture  │              │
│(schema_capture.py)│            │
└─────────────────┘              │
```

### File Structure
```
Neo4J/
├── main.py                 # Main CLI application with session management
├── ai_agent.py            # Enhanced AI agent with session tracking
├── claude_client.py       # Claude API integration
├── neo4j_client.py        # Neo4j database client
├── error_handler.py       # Enhanced error analysis with session context
├── session_manager.py     # Session management and persistent storage
├── graphviz_schema.py     # GraphViz-based schema visualization
├── schema_capture.py      # HTML capture and browser integration
├── config.py              # Configuration management
├── requirements.txt       # Python dependencies
├── env.example           # Environment template
├── .env                  # Your environment variables (keep private)
├── .gitignore           # Git ignore rules
├── sessions/             # Session storage directory (auto-created)
│   └── session_*.json   # Individual session files
├── schema_diagrams/      # Generated schema diagrams (auto-created)
└── README.md            # This documentation
```

## 📊 Session Analytics

### Tracked Metrics
- **Success Rates**: Overall and per-session success rates
- **Error Patterns**: Common error types and their frequency
- **Query Patterns**: User behavior and query preferences
- **Performance Metrics**: Execution times and retry counts
- **Learning Progress**: How the AI improves over time

### Analytics Commands
```bash
# View current session summary
python3 main.py sessions

# Detailed statistics across all sessions
python3 main.py stats

# View session files directly
ls sessions/
```

## 📊 Output Features

### Rich Terminal Display
- **Color-coded Results**: Different colors for success, errors, and information
- **Formatted Tables**: Beautiful tables for query results and session data
- **Progress Indicators**: Shows retry attempts and processing status
- **Emoji Icons**: Visual indicators for different types of information
- **Panel Layouts**: Organized information in bordered panels
- **Session Information**: Real-time session stats and context

### Schema Visualization
- **GraphViz Diagrams**: Professional graph visualizations
- **HTML Exports**: Browser-compatible interactive diagrams
- **Statistics Summary**: Live counts and relationship patterns
- **Export Options**: Print, PDF, and text file downloads

### Generated Files
All schema diagrams are saved in the `schema_diagrams/` directory:
- `neo4j_schema_YYYYMMDD_HHMMSS.png` - PNG visualization
- `neo4j_schema_YYYYMMDD_HHMMSS.svg` - SVG visualization  
- `neo4j_schema_YYYYMMDD_HHMMSS.pdf` - PDF visualization
- `neo4j_schema_YYYYMMDD_HHMMSS.dot` - GraphViz source
- `schema_diagram_YYYYMMDD_HHMMSS.html` - Interactive HTML

Session data is saved in the `sessions/` directory:
- `session_YYYYMMDD_HHMMSS.json` - Individual session data

## 🔍 Troubleshooting

### Common Issues

#### Connection Problems
```bash
# Check Neo4j connection
python3 main.py info
```

#### API Key Issues
- Ensure your Claude API key is correctly set in `.env`
- Verify the API key has sufficient credits

#### GraphViz Issues
```bash
# Check if GraphViz is installed
which dot

# Install GraphViz if missing
brew install graphviz  # macOS
```

#### Session Issues
```bash
# View session status
python3 main.py sessions

# Check session files
ls sessions/

# View detailed error patterns
python3 main.py stats
```

#### Query Failures
- The system automatically retries with intelligent error correction
- Check the detailed error messages in the output
- Use the retry attempt history to understand what went wrong
- Review session statistics for error patterns

### Debug Mode
Enable detailed logging by setting the log level in the code or using environment variables.

## 🤝 Contributing

This is a personal AI agent project. Feel free to fork and modify for your own needs!

## 📝 License

This project is for personal use. Please respect the terms of service for Claude API and Neo4j.

## 🎯 Future Enhancements

- [ ] Multi-database session management
- [ ] Advanced query performance analysis
- [ ] Real-time schema monitoring
- [ ] Integration with Neo4j Browser
- [ ] Batch query processing
- [ ] Custom schema templates
- [ ] Session sharing and collaboration
- [ ] Advanced error prediction
- [ ] Query optimization suggestions

## 💡 Tips

1. **Start with schema exploration** to understand your database structure
2. **Use natural language** - be as descriptive as possible in your questions
3. **Check session statistics** to track your progress and common errors
4. **Review error patterns** to learn from past mistakes
5. **Use the interactive mode** for complex multi-step analysis
6. **Open GraphViz files** in your browser or image viewer for best visualization
7. **Use PDF format** for printing or sharing professional documentation
8. **Monitor session analytics** to understand your query patterns
9. **Let the AI learn** - the system gets smarter with each session

## 🎨 GraphViz Features

### Professional Visualization
- **Industry Standard**: GraphViz is the gold standard for graph visualization
- **Multiple Layouts**: Automatic optimal positioning of nodes and edges
- **Color Schemes**: Predefined color palettes for different node types
- **Scalable Output**: Vector formats scale to any size without quality loss

### Customization Options
- **Node Shapes**: Boxes, ellipses, diamonds for different entity types
- **Edge Styles**: Different line styles and colors for relationships
- **Clustering**: Logical grouping of related entities
- **Labels**: Detailed labeling with counts and descriptions

### Output Quality
- **Print Ready**: PDF format perfect for documentation
- **Web Compatible**: SVG format works in all modern browsers
- **High Resolution**: PNG format suitable for presentations
- **Editable Source**: DOT files can be modified with any text editor

## 🚀 Key Benefits

### For Data Analysts
- **Natural Language Queries**: No need to learn Cypher syntax
- **Intelligent Error Correction**: Automatic fixing of common mistakes
- **Session Memory**: Context preserved across multiple queries
- **Professional Visualizations**: Publication-ready schema diagrams

### For Developers
- **Learning System**: AI improves with each interaction
- **Error Pattern Recognition**: Identifies and prevents common issues
- **Session Analytics**: Track performance and usage patterns
- **Persistent Storage**: All work saved automatically

### For Teams
- **Session Sharing**: Share session files for collaboration
- **Error Learning**: Team benefits from collective error patterns
- **Documentation**: Auto-generated visual schema diagrams
- **Performance Tracking**: Monitor query success rates over time

---

**Happy querying with enhanced AI intelligence! 🚀🧠**

<<<<<<< HEAD
*Built with ❤️ using Claude AI, Neo4j, and GraphViz*
=======
*Built with ❤️ using Claude AI, Neo4j, GraphViz, and advanced session management*
>>>>>>> fixed bugs and improved
