"""Schema diagram capture and image generation functionality."""
import os
import base64
import webbrowser
from typing import Dict, Any, Optional
from datetime import datetime
import logging

logger = logging.getLogger(__name__)

class SchemaCapture:
    """Handle schema diagram capture and image generation."""
    
    def __init__(self):
        """Initialize schema capture."""
        self.output_dir = "schema_diagrams"
        self._ensure_output_dir()
    
    def _ensure_output_dir(self):
        """Ensure output directory exists."""
        if not os.path.exists(self.output_dir):
            os.makedirs(self.output_dir)
            logger.info(f"Created output directory: {self.output_dir}")
    
    def capture_schema_as_html(self, visual_diagram: str, schema_data: Dict[str, Any]) -> str:
        """Create an HTML file with the schema diagram that can be opened in browser."""
        try:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"schema_diagram_{timestamp}.html"
            filepath = os.path.join(self.output_dir, filename)
            
            # Create HTML content with styled schema diagram
            html_content = self._generate_html_content(visual_diagram, schema_data, timestamp)
            
            with open(filepath, 'w', encoding='utf-8') as f:
                f.write(html_content)
            
            logger.info(f"Created HTML schema diagram: {filepath}")
            return filepath
            
        except Exception as e:
            logger.error(f"Failed to create HTML schema diagram: {e}")
            return None
    
    def _generate_html_content(self, visual_diagram: str, schema_data: Dict[str, Any], timestamp: str) -> str:
        """Generate HTML content for schema diagram."""
        
        # Convert ASCII diagram to HTML
        html_diagram = visual_diagram.replace('\n', '<br>')
        html_diagram = html_diagram.replace(' ', '&nbsp;')
        html_diagram = html_diagram.replace('┌', '<span style="color: #00ff00;">┌</span>')
        html_diagram = html_diagram.replace('┐', '<span style="color: #00ff00;">┐</span>')
        html_diagram = html_diagram.replace('└', '<span style="color: #00ff00;">└</span>')
        html_diagram = html_diagram.replace('┘', '<span style="color: #00ff00;">┘</span>')
        html_diagram = html_diagram.replace('─', '<span style="color: #00ff00;">─</span>')
        html_diagram = html_diagram.replace('│', '<span style="color: #00ff00;">│</span>')
        html_diagram = html_diagram.replace('├', '<span style="color: #00ff00;">├</span>')
        html_diagram = html_diagram.replace('┤', '<span style="color: #00ff00;">┤</span>')
        html_diagram = html_diagram.replace('┡', '<span style="color: #00ff00;">┡</span>')
        html_diagram = html_diagram.replace('╇', '<span style="color: #00ff00;">╇</span>')
        html_diagram = html_diagram.replace('┏', '<span style="color: #00ff00;">┏</span>')
        html_diagram = html_diagram.replace('┓', '<span style="color: #00ff00;">┓</span>')
        html_diagram = html_diagram.replace('┗', '<span style="color: #00ff00;">┗</span>')
        html_diagram = html_diagram.replace('┛', '<span style="color: #00ff00;">┛</span>')
        html_diagram = html_diagram.replace('┣', '<span style="color: #00ff00;">┣</span>')
        html_diagram = html_diagram.replace('┫', '<span style="color: #00ff00;">┫</span>')
        html_diagram = html_diagram.replace('┣', '<span style="color: #00ff00;">┣</span>')
        html_diagram = html_diagram.replace('┫', '<span style="color: #00ff00;">┫</span>')
        html_diagram = html_diagram.replace('╋', '<span style="color: #00ff00;">╋</span>')
        
        # Extract schema statistics
        labels = schema_data.get('labels', [])
        rel_types = schema_data.get('relationship_types', [])
        prop_keys = schema_data.get('property_keys', [])
        
        html_content = f"""
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Neo4j Schema Diagram - {timestamp}</title>
    <style>
        body {{
            font-family: 'Courier New', monospace;
            background-color: #1e1e1e;
            color: #ffffff;
            margin: 0;
            padding: 20px;
            line-height: 1.4;
        }}
        .container {{
            max-width: 1200px;
            margin: 0 auto;
            background-color: #2d2d2d;
            padding: 20px;
            border-radius: 10px;
            box-shadow: 0 4px 8px rgba(0,0,0,0.3);
        }}
        .header {{
            text-align: center;
            margin-bottom: 30px;
            border-bottom: 2px solid #00ff00;
            padding-bottom: 20px;
        }}
        .title {{
            font-size: 2.5em;
            color: #00ff00;
            margin: 0;
            text-shadow: 0 0 10px #00ff00;
        }}
        .subtitle {{
            color: #888;
            margin-top: 10px;
        }}
        .diagram {{
            background-color: #000;
            padding: 20px;
            border-radius: 8px;
            margin: 20px 0;
            border: 1px solid #333;
            overflow-x: auto;
            font-size: 14px;
            line-height: 1.2;
        }}
        .stats {{
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
            gap: 20px;
            margin: 30px 0;
        }}
        .stat-card {{
            background-color: #3d3d3d;
            padding: 15px;
            border-radius: 8px;
            border-left: 4px solid #00ff00;
        }}
        .stat-number {{
            font-size: 2em;
            color: #00ff00;
            font-weight: bold;
        }}
        .stat-label {{
            color: #ccc;
            margin-top: 5px;
        }}
        .node-types, .relationship-types {{
            margin: 20px 0;
        }}
        .type-list {{
            display: flex;
            flex-wrap: wrap;
            gap: 10px;
        }}
        .type-tag {{
            background-color: #4a4a4a;
            color: #00ff00;
            padding: 5px 10px;
            border-radius: 15px;
            font-size: 0.9em;
            border: 1px solid #00ff00;
        }}
        .footer {{
            text-align: center;
            margin-top: 30px;
            padding-top: 20px;
            border-top: 1px solid #333;
            color: #888;
        }}
        .print-btn {{
            background-color: #00ff00;
            color: #000;
            border: none;
            padding: 10px 20px;
            border-radius: 5px;
            cursor: pointer;
            font-weight: bold;
            margin: 10px;
        }}
        .print-btn:hover {{
            background-color: #00cc00;
        }}
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1 class="title">🗺️ Neo4j Schema Diagram</h1>
            <p class="subtitle">Generated on {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}</p>
        </div>
        
        <div class="stats">
            <div class="stat-card">
                <div class="stat-number">{len(labels)}</div>
                <div class="stat-label">Node Types</div>
            </div>
            <div class="stat-card">
                <div class="stat-number">{len(rel_types)}</div>
                <div class="stat-label">Relationship Types</div>
            </div>
            <div class="stat-card">
                <div class="stat-number">{len(prop_keys)}</div>
                <div class="stat-label">Property Keys</div>
            </div>
        </div>
        
        <div class="diagram">
            {html_diagram}
        </div>
        
        <div class="node-types">
            <h3 style="color: #00ff00;">📦 Node Types</h3>
            <div class="type-list">
                {''.join([f'<span class="type-tag">{label}</span>' for label in labels])}
            </div>
        </div>
        
        <div class="relationship-types">
            <h3 style="color: #00ff00;">🔗 Relationship Types</h3>
            <div class="type-list">
                {''.join([f'<span class="type-tag">{rel_type}</span>' for rel_type in rel_types])}
            </div>
        </div>
        
        <div style="text-align: center; margin: 30px 0;">
            <button class="print-btn" onclick="window.print()">🖨️ Print/Save as PDF</button>
            <button class="print-btn" onclick="downloadAsText()">💾 Download as Text</button>
        </div>
        
        <div class="footer">
            <p>Generated by Neo4j AI Agent</p>
            <p>This diagram shows the complete schema structure of your Neo4j database</p>
        </div>
    </div>
    
    <script>
        function downloadAsText() {{
            const textContent = `{visual_diagram.replace('`', '\\`')}`;
            const blob = new Blob([textContent], {{ type: 'text/plain' }});
            const url = URL.createObjectURL(blob);
            const a = document.createElement('a');
            a.href = url;
            a.download = 'neo4j_schema_{timestamp}.txt';
            document.body.appendChild(a);
            a.click();
            document.body.removeChild(a);
            URL.revokeObjectURL(url);
        }}
    </script>
</body>
</html>
        """
        
        return html_content
    
    def open_in_browser(self, filepath: str) -> bool:
        """Open the HTML file in the default browser."""
        try:
            if filepath and os.path.exists(filepath):
                webbrowser.open(f"file://{os.path.abspath(filepath)}")
                logger.info(f"Opened schema diagram in browser: {filepath}")
                return True
            return False
        except Exception as e:
            logger.error(f"Failed to open in browser: {e}")
            return False
    
    def get_file_url(self, filepath: str) -> str:
        """Get file URL for opening in browser."""
        if filepath and os.path.exists(filepath):
            return f"file://{os.path.abspath(filepath)}"
        return None

# Global schema capture instance
schema_capture = SchemaCapture()
