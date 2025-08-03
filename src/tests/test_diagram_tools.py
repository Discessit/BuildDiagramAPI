import pytest
import os
from src.tools.diagram_tools import DiagramTool
from src.utils.logger import logger

@pytest.fixture
def diagram_tool(tmp_path):
    return DiagramTool(str(tmp_path))

def test_create_diagram(diagram_tool):
    spec = {
        "name": "TestDiagram",
        "nodes": [
            {"id": "lb", "type": "load_balancer", "label": "Load Balancer"},
            {"id": "web_cluster", "type": "cluster", "label": "Web Tier", "nodes": [
                {"id": "web1", "type": "compute", "label": "Web Server 1"}
            ]},
            {"id": "db", "type": "database", "label": "Database"},
            {"id": "monitor", "type": "monitoring", "label": "CloudWatch"}
        ],
        "connections": [
            {"source": "lb", "target": "web1"},
            {"source": "web1", "target": "db"},
            {"source": "web1", "target": "monitor"}
        ]
    }
    output_path = diagram_tool.create_diagram(spec["name"], spec["nodes"], spec["connections"])
    assert os.path.exists(output_path)
    logger.info(f"Test diagram created at: {output_path}")

def test_create_diagram_invalid_node_type(diagram_tool):
    spec = {
        "name": "InvalidDiagram",
        "nodes": [
            {"id": "invalid", "type": "unknown", "label": "Invalid Node"}
        ],
        "connections": []
    }
    output_path = diagram_tool.create_diagram(spec["name"], spec["nodes"], spec["connections"])
    assert os.path.exists(output_path)
    logger.info("Tested invalid node type handling (no exception expected)")
