import google.generativeai as genai
import os
from dotenv import load_dotenv
from src.utils.logger import logger
from google.api_core.exceptions import GoogleAPIError
import json

load_dotenv()


class LLMService:
    def __init__(self):
        api_key = os.getenv("GEMINI_API_KEY")
        if not api_key:
            logger.error("GEMINI_API_KEY not set")
            raise ValueError("GEMINI_API_KEY not set")
        genai.configure(api_key=api_key)
        try:
            self.model = genai.GenerativeModel("gemini-2.5-flash")
            logger.info("Gemini model initialized successfully")
        except Exception as e:
            logger.error(f"Failed to initialize Gemini model: {str(e)}")
            raise ValueError(f"Failed to initialize Gemini model: {str(e)}")


    async def generate_diagram_spec(self, description: str) -> str:
        prompt = (
            "Generate a JSON specification for a diagram based on: " + description + "\n"
            "Supported node types: compute, database, queue, load_balancer, monitoring, cluster.\n"
            "- Use 'monitoring' for CloudWatch or any monitoring-related components.\n"
            "- Connections must be between specific nodes (e.g., compute, database, queue, load_balancer, monitoring) or from a cluster to a node.\n"
            "- Do NOT create connections to or from individual nodes inside a cluster; connect the cluster itself to shared resources (queue, database, monitoring).\n"
            "- Minimize connections, include only critical relationships (e.g., API Gateway to services cluster, services cluster to queue, database, and monitoring).\n"
            "Example for a basic web application:\n"
            "```json\n"
            '{\n'
            '    "name": "WebApp",\n'
            '    "nodes": [\n'
            '        {"id": "lb", "type": "load_balancer", "label": "Load Balancer"},\n'
            '        {\n'
            '            "id": "web_cluster",\n'
            '            "type": "cluster",\n'
            '            "label": "Web Tier",\n'
            '            "nodes": [\n'
            '                {"id": "web1", "type": "compute", "label": "Web Server 1"},\n'
            '                {"id": "web2", "type": "compute", "label": "Web Server 2"}\n'
            '            ]\n'
            '        },\n'
            '        {"id": "db", "type": "database", "label": "Database"},\n'
            '        {"id": "monitor", "type": "monitoring", "label": "CloudWatch"}\n'
            '    ],\n'
            '    "connections": [\n'
            '        {"source": "lb", "target": "web_cluster"},\n'
            '        {"source": "web_cluster", "target": "db"},\n'
            '        {"source": "web_cluster", "target": "monitor"}\n'
            '    ]\n'
            '}\n'
            "```\n"
            "Return ONLY valid JSON enclosed in ```json\n...\n```. Do not include any additional text, explanations, or comments outside the JSON."
        )
        try:
            logger.info(f"Sending request to Gemini API with description: {description[:50]}...")
            response = await self.model.generate_content_async(prompt)
            text = response.text.strip() if response.text else ""
            logger.debug(f"Raw LLM response: {text}")
            if not text:
                logger.error("LLM returned empty response")
                raise ValueError("LLM returned empty response")
            if text.startswith("```json") and text.endswith("```"):
                text = text[7:-3].strip()
            logger.debug(f"Parsed LLM response: {text}")
            json.loads(text)  # Validate JSON
            return text
        except json.JSONDecodeError as e:
            logger.error(f"LLM returned invalid JSON: {text}")
            raise ValueError(f"LLM returned invalid JSON: {str(e)}")
        except GoogleAPIError as e:
            logger.error(f"Gemini API error: {str(e)}")
            raise ValueError(f"Gemini API error: {str(e)}")
        except Exception as e:
            logger.error(f"LLM request failed: {str(e)}")
            raise ValueError(f"LLM request failed: {str(e)}")


    async def assistant_response(self, query: str) -> dict:
        prompt = (
            "You are a helpful assistant for creating diagrams using the Python 'diagrams' package (NOT Mermaid). Based on the user query, respond appropriately:\n"
            "- If the query clearly requests a diagram, generate a JSON diagram specification with 'nodes' and 'connections' as shown below.\n"
            "- If the query is unclear, ask clarifying questions.\n"
            "- If the query asks for an explanation, provide a clear explanation of how to build the diagram.\n"
            "\n"
            f"Query: {query}\n"
            "\n"
            "Return a JSON response with:\n"
            "- 'type': 'diagram_spec' (for diagram), 'clarification' (for questions), or 'explanation' (for explanation)\n"
            "- 'content': The diagram spec (with 'name', 'nodes', 'connections'), questions, or explanation text\n"
            "\n"
            "Supported node types: compute, database, queue, load_balancer, monitoring, cluster.\n"
            "- Use 'monitoring' for CloudWatch or any monitoring-related components.\n"
            "- Connections must be between specific nodes or from a cluster to a node.\n"
            "- Do NOT create connections to or from individual nodes inside a cluster.\n"
            "- Do NOT use Mermaid or any other format; return JSON as shown in the example.\n"
            "Example for a basic web application:\n"
            "```json\n"
            '{\n'
            '    "type": "diagram_spec",\n'
            '    "content": {\n'
            '        "name": "WebApp",\n'
            '        "nodes": [\n'
            '            {"id": "lb", "type": "load_balancer", "label": "Load Balancer"},\n'
            '            {"id": "web_cluster", "type": "cluster", "label": "Web Tier", "nodes": [\n'
            '                {"id": "web1", "type": "compute", "label": "Web Server 1"},\n'
            '                {"id": "web2", "type": "compute", "label": "Web Server 2"}\n'
            '            ]},\n'
            '            {"id": "db", "type": "database", "label": "Database"},\n'
            '            {"id": "monitor", "type": "monitoring", "label": "CloudWatch"}\n'
            '        ],\n'
            '        "connections": [\n'
            '            {"source": "lb", "target": "web_cluster"},\n'
            '            {"source": "web_cluster", "target": "db"},\n'
            '            {"source": "web_cluster", "target": "monitor"}\n'
            '        ]\n'
            '    }\n'
            '}\n'
            "```\n"
            "Return ONLY valid JSON enclosed in ```json\n...\n```. Do not include any additional text or Mermaid code."
        )
        try:
            logger.info(f"Sending assistant query to Gemini API: {query[:50]}...")
            response = await self.model.generate_content_async(prompt)
            text = response.text.strip() if response.text else ""
            logger.debug(f"Raw assistant response: {text}")
            if not text:
                logger.error("Assistant returned empty response")
                raise ValueError("Assistant returned empty response")
            if text.startswith("```json") and text.endswith("```"):
                text = text[7:-3].strip()
            logger.debug(f"Parsed assistant response: {text}")
            response_dict = json.loads(text)  
            return response_dict
        except json.JSONDecodeError as e:
            logger.error(f"Assistant returned invalid JSON: {text}")
            raise ValueError(f"Assistant returned invalid JSON: {str(e)}")
        except GoogleAPIError as e:
            logger.error(f"Gemini API error in assistant: {str(e)}")
            raise ValueError(f"Gemini API error in assistant: {str(e)}")
        except Exception as e:
            logger.error(f"Assistant request failed: {str(e)}")
            raise ValueError(f"Assistant request failed: {str(e)}")
        