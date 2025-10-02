"""GraphViz-based schema diagram generator for Neo4j."""
import os
import logging
from typing import Dict, List, Any, Optional, Tuple
from datetime import datetime
import graphviz
from neo4j_client import neo4j_client

logger = logging.getLogger(__name__)

class GraphVizSchemaGenerator:
    """Generate professional schema diagrams using GraphViz."""
    
    def __init__(self):
        """Initialize GraphViz schema generator."""
        self.output_dir = "schema_diagrams"
        self._ensure_output_dir()
        
        # Color schemes for different node types
        self.node_colors = {
            'User': '#FF6B6B',      # Red
            'Post': '#4ECDC4',      # Teal
            'Comment': '#45B7D1',   # Blue
            'Tag': '#96CEB4',       # Green
            'Badge': '#FFEAA7',     # Yellow
            'Vote': '#DDA0DD',      # Plum
            'Question': '#98D8C8',  # Mint
            'Answer': '#F7DC6F',    # Light Yellow
            'default': '#BDC3C7'    # Gray
        }
        
        # Relationship colors
        self.relationship_colors = {
            'HAS_BADGE': '#FF6B6B',
            'OWNED_BY': '#4ECDC4',
            'HISTORY_OF': '#45B7D1',
            'LINKED_TO': '#96CEB4',
            'ON_POST': '#FFEAA7',
            'AUTHORED_BY': '#DDA0DD',
            'default': '#BDC3C7'
        }
    
    def _ensure_output_dir(self):
        """Ensure output directory exists."""
        if not os.path.exists(self.output_dir):
            os.makedirs(self.output_dir)
            logger.info(f"Created output directory: {self.output_dir}")
    
    def generate_schema_diagram(self) -> Dict[str, Any]:
        """Generate a GraphViz schema diagram."""
        try:
            # Get schema data
            schema_data = neo4j_client.get_schema()
            
            # Get relationship patterns
            rel_patterns = self._get_relationship_patterns()
            
            # Generate GraphViz diagram
            diagram_files = self._create_graphviz_diagram(schema_data, rel_patterns)
            
            return {
                "success": True,
                "diagram_files": diagram_files,
                "schema_data": schema_data,
                "relationship_patterns": rel_patterns,
                "raw_output": f"Generated GraphViz schema diagram with {len(schema_data['labels'])} node types and {len(schema_data['relationship_types'])} relationship types"
            }
            
        except Exception as e:
            logger.error(f"Failed to generate GraphViz schema: {e}")
            return {
                "success": False,
                "error": str(e),
                "raw_output": f"ERROR: {str(e)}"
            }
    
    def _get_relationship_patterns(self) -> List[Dict[str, Any]]:
        """Get detailed relationship patterns with counts."""
        try:
            query = """
            MATCH (a)-[r]->(b)
            WITH labels(a) as fromLabels, type(r) as relationshipType, labels(b) as toLabels, count(r) as count
            RETURN fromLabels, relationshipType, toLabels, count
            ORDER BY count DESC
            LIMIT 20
            """
            
            result = neo4j_client.execute_query(query)
            
            if result["success"]:
                return result["data"]
            else:
                logger.error(f"Failed to get relationship patterns: {result.get('error')}")
                return []
                
        except Exception as e:
            logger.error(f"Error getting relationship patterns: {e}")
            return []
    
    def _create_graphviz_diagram(self, schema_data: Dict[str, Any], rel_patterns: List[Dict[str, Any]]) -> Dict[str, str]:
        """Create GraphViz diagram files."""
        try:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            
            # Create the main diagram
            dot = graphviz.Digraph(comment='Neo4j Schema Diagram')
            dot.attr(rankdir='TB', size='12,16', ratio='auto')
            dot.attr('node', shape='box', style='rounded,filled', fontname='Helvetica', fontsize='10')
            dot.attr('edge', fontname='Helvetica', fontsize='8')
            
            # Set graph attributes
            dot.attr('graph', 
                    bgcolor='white',
                    fontname='Helvetica',
                    fontsize='14',
                    label=f'Neo4j Database Schema - Generated: {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}',
                    labelloc='t',
                    labeljust='c')
            
            # Add title node
            with dot.subgraph(name='cluster_title') as title:
                title.attr(style='filled', color='lightgray', fontsize='16', fontname='Helvetica-Bold')
                title.attr('node', style='invis')
                title.node('title', 'Neo4j Schema Diagram', shape='plaintext')
            
            # Add nodes (entity types)
            labels = schema_data.get('labels', [])
            node_counts = self._get_node_counts(labels)
            
            with dot.subgraph(name='cluster_nodes') as nodes:
                nodes.attr(style='filled', color='lightblue', label='Node Types (Entities)', fontsize='12', fontname='Helvetica-Bold')
                nodes.attr('node', shape='box', style='rounded,filled')
                
                for label in labels:
                    count = node_counts.get(label, 0)
                    color = self.node_colors.get(label, self.node_colors['default'])
                    nodes.node(label, f"{label}\\n({count:,} nodes)", fillcolor=color, fontcolor='black')
            
            # Add relationships
            rel_types = schema_data.get('relationship_types', [])
            
            with dot.subgraph(name='cluster_relationships') as rels:
                rels.attr(style='filled', color='lightyellow', label='Relationship Types', fontsize='12', fontname='Helvetica-Bold')
                rels.attr('node', shape='diamond', style='filled')
                
                for rel_type in rel_types:
                    color = self.relationship_colors.get(rel_type, self.relationship_colors['default'])
                    rels.node(f"rel_{rel_type}", rel_type, fillcolor=color, fontcolor='black')
            
            # Add relationship connections based on patterns
            for pattern in rel_patterns[:15]:  # Limit to top 15 to avoid clutter
                from_labels = pattern.get('fromLabels', [])
                rel_type = pattern.get('relationshipType', '')
                to_labels = pattern.get('toLabels', [])
                count = pattern.get('count', 0)
                
                if from_labels and to_labels and rel_type:
                    from_label = from_labels[0] if from_labels else 'Unknown'
                    to_label = to_labels[0] if to_labels else 'Unknown'
                    
                    # Create edge with count information
                    dot.edge(from_label, f"rel_{rel_type}", 
                            label=f"{count:,}", 
                            color=self.relationship_colors.get(rel_type, self.relationship_colors['default']),
                            penwidth=str(min(max(count/100, 1), 5)))  # Thickness based on count
                    dot.edge(f"rel_{rel_type}", to_label, 
                            color=self.relationship_colors.get(rel_type, self.relationship_colors['default']),
                            penwidth=str(min(max(count/100, 1), 5)))
            
            # Generate files in multiple formats
            base_filename = f"neo4j_schema_{timestamp}"
            diagram_files = {}
            
            # Generate PNG
            try:
                png_path = dot.render(filename=base_filename, 
                                    directory=self.output_dir, 
                                    format='png', 
                                    cleanup=True)
                diagram_files['png'] = os.path.join(self.output_dir, f"{base_filename}.png")
                logger.info(f"Generated PNG diagram: {diagram_files['png']}")
            except Exception as e:
                logger.error(f"Failed to generate PNG: {e}")
            
            # Generate SVG
            try:
                svg_path = dot.render(filename=base_filename, 
                                    directory=self.output_dir, 
                                    format='svg', 
                                    cleanup=True)
                diagram_files['svg'] = os.path.join(self.output_dir, f"{base_filename}.svg")
                logger.info(f"Generated SVG diagram: {diagram_files['svg']}")
            except Exception as e:
                logger.error(f"Failed to generate SVG: {e}")
            
            # Generate PDF
            try:
                pdf_path = dot.render(filename=base_filename, 
                                    directory=self.output_dir, 
                                    format='pdf', 
                                    cleanup=True)
                diagram_files['pdf'] = os.path.join(self.output_dir, f"{base_filename}.pdf")
                logger.info(f"Generated PDF diagram: {diagram_files['pdf']}")
            except Exception as e:
                logger.error(f"Failed to generate PDF: {e}")
            
            # Save DOT source
            dot_source = dot.source
            dot_file = os.path.join(self.output_dir, f"{base_filename}.dot")
            with open(dot_file, 'w', encoding='utf-8') as f:
                f.write(dot_source)
            diagram_files['dot'] = dot_file
            logger.info(f"Generated DOT source: {diagram_files['dot']}")
            
            return diagram_files
            
        except Exception as e:
            logger.error(f"Failed to create GraphViz diagram: {e}")
            raise
    
    def _get_node_counts(self, labels: List[str]) -> Dict[str, int]:
        """Get count of nodes for each label."""
        node_counts = {}
        for label in labels:
            try:
                query = f"MATCH (n:{label}) RETURN count(n) as count"
                result = neo4j_client.execute_query(query)
                if result["success"] and result["data"]:
                    node_counts[label] = result["data"][0]["count"]
                else:
                    node_counts[label] = 0
            except Exception as e:
                logger.warning(f"Could not get count for label {label}: {e}")
                node_counts[label] = 0
        return node_counts
    
    def get_visual_schema(self) -> Dict[str, Any]:
        """Get visual schema diagram with ASCII art and GraphViz files."""
        try:
            # Get schema data
            schema_data = neo4j_client.get_schema()
            
            # Get detailed relationship patterns
            rel_patterns = self._get_relationship_patterns()
            
            # Generate GraphViz diagrams
            graphviz_result = self.generate_schema_diagram()
            
            # Generate ASCII visual representation for terminal
            visual_diagram = self._create_ascii_diagram(schema_data, rel_patterns)
            
            # Create HTML file for browser viewing
            from schema_capture import schema_capture
            html_filepath = schema_capture.capture_schema_as_html(visual_diagram, schema_data)
            html_url = schema_capture.get_file_url(html_filepath) if html_filepath else None
            
            return {
                "success": True,
                "visual_diagram": visual_diagram,
                "schema_data": schema_data,
                "relationship_patterns": rel_patterns,
                "html_filepath": html_filepath,
                "html_url": html_url,
                "graphviz_files": graphviz_result.get("diagram_files", {}),
                "raw_output": f"Generated GraphViz schema diagrams with {len(schema_data['labels'])} node types and {len(schema_data['relationship_types'])} relationship types"
            }
            
        except Exception as e:
            logger.error(f"Failed to generate visual schema: {e}")
            return {
                "success": False,
                "error": str(e),
                "raw_output": f"ERROR: {str(e)}"
            }
    
    def _create_ascii_diagram(self, schema_data: Dict[str, Any], rel_patterns: List[Dict[str, Any]]) -> str:
        """Create ASCII art visual diagram of the schema."""
        
        labels = schema_data.get("labels", [])
        rel_types = schema_data.get("relationship_types", [])
        
        diagram = []
        diagram.append("┌" + "─" * 80 + "┐")
        diagram.append("│" + " " * 20 + "🗺️  NEO4J SCHEMA DIAGRAM" + " " * 35 + "│")
        diagram.append("├" + "─" * 80 + "┤")
        
        # Node types section
        diagram.append("│" + " " * 5 + "📦 NODE TYPES (Entities)" + " " * 52 + "│")
        diagram.append("├" + "─" * 80 + "┤")
        
        # Create a grid layout for nodes
        max_nodes_per_row = 3
        for i in range(0, len(labels), max_nodes_per_row):
            row_labels = labels[i:i + max_nodes_per_row]
            row_text = "│"
            
            for j, label in enumerate(row_labels):
                # Create a box for each node type
                box_width = 20
                label_text = label[:box_width-2].center(box_width-2)
                row_text += f" ┌{'─' * (box_width-2)}┐"
                
            diagram.append(row_text)
            
            # Add label names
            row_text = "│"
            for label in row_labels:
                box_width = 20
                label_text = f"│{label[:box_width-2].center(box_width-2)}│"
                row_text += f" {label_text}"
            diagram.append(row_text)
            
            # Close boxes
            row_text = "│"
            for label in row_labels:
                box_width = 20
                row_text += f" └{'─' * (box_width-2)}┘"
            diagram.append(row_text)
            
            if i + max_nodes_per_row < len(labels):
                diagram.append("├" + "─" * 80 + "┤")
        
        # Relationship types section
        diagram.append("├" + "─" * 80 + "┤")
        diagram.append("│" + " " * 5 + "🔗 RELATIONSHIP TYPES" + " " * 53 + "│")
        diagram.append("├" + "─" * 80 + "┤")
        
        for rel_type in rel_types[:10]:  # Show top 10
            rel_text = f"│ • {rel_type}"
            # Add padding to fill the line
            padding = 80 - len(rel_text) - 1
            diagram.append(rel_text + " " * padding + "│")
        
        # Relationship patterns section
        if rel_patterns:
            diagram.append("├" + "─" * 80 + "┤")
            diagram.append("│" + " " * 5 + "📊 RELATIONSHIP PATTERNS (Top 5)" + " " * 42 + "│")
            diagram.append("├" + "─" * 80 + "┤")
            
            for pattern in rel_patterns[:5]:
                from_labels = pattern.get("fromLabels", [])
                rel_type = pattern.get("relationshipType", "")
                to_labels = pattern.get("toLabels", [])
                count = pattern.get("count", 0)
                
                from_str = str(from_labels[0]) if from_labels else "Node"
                to_str = str(to_labels[0]) if to_labels else "Node"
                
                pattern_text = f"│ {from_str} ──[{rel_type}]──> {to_str} ({count:,})"
                padding = 80 - len(pattern_text) - 1
                diagram.append(pattern_text + " " * padding + "│")
        
        diagram.append("└" + "─" * 80 + "┘")
        
        return "\n".join(diagram)
    
    def get_schema_summary(self) -> str:
        """Get a summary of the schema for terminal display."""
        try:
            schema_data = neo4j_client.get_schema()
            rel_patterns = self._get_relationship_patterns()
            
            summary = []
            summary.append("📊 SCHEMA SUMMARY")
            summary.append("=" * 50)
            summary.append(f"Node Types: {len(schema_data.get('labels', []))}")
            summary.append(f"Relationship Types: {len(schema_data.get('relationship_types', []))}")
            summary.append(f"Property Keys: {len(schema_data.get('property_keys', []))}")
            summary.append(f"Relationship Patterns: {len(rel_patterns)}")
            
            if rel_patterns:
                summary.append("\n🔗 Top Relationship Patterns:")
                for i, pattern in enumerate(rel_patterns[:5], 1):
                    from_labels = pattern.get("fromLabels", [])
                    rel_type = pattern.get("relationshipType", "")
                    to_labels = pattern.get("toLabels", [])
                    count = pattern.get("count", 0)
                    
                    from_str = str(from_labels[0]) if from_labels else "Node"
                    to_str = str(to_labels[0]) if to_labels else "Node"
                    
                    summary.append(f"  {i}. {from_str} --[{rel_type}]--> {to_str} ({count:,})")
            
            return "\n".join(summary)
            
        except Exception as e:
            return f"Error generating schema summary: {e}"
    

# Global GraphViz schema generator
graphviz_schema_generator = GraphVizSchemaGenerator()
