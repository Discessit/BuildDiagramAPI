import json
from src.services.llm_service import LLMService
from src.tools.diagram_tools import DiagramTool
from src.utils.logger import logger
import os


class DiagramService:
    def __init__(self):
        self.llm_service = LLMService()
        self.diagram_tool = DiagramTool(os.getenv("TEMP_DIR", "tmp"))


    async def generate_diagram(self, description: str) -> str:
        try:
            logger.info("Calling LLM to generate diagram specification")
            spec_text = await self.llm_service.generate_diagram_spec(description)
            logger.debug(f"LLM response: {spec_text}")
            if not spec_text:
                logger.error("LLM returned empty response")
                raise ValueError("LLM returned empty response")
            spec = json.loads(spec_text)
            if not spec.get("nodes") or not spec.get("connections"):
                logger.error("LLM returned empty diagram specification")
                raise ValueError("LLM returned empty diagram specification")
            output_path = self.diagram_tool.create_diagram(
                name=spec["name"],
                nodes=spec["nodes"],
                connections=spec["connections"]
            )
            return output_path
        except json.JSONDecodeError as e:
            logger.error(f"Invalid JSON from LLM: {str(e)}")
            raise ValueError(f"Invalid JSON from LLM: {str(e)}")
        except Exception as e:
            logger.error(f"Diagram generation failed: {str(e)}")
            raise ValueError(f"Diagram generation failed: {str(e)}")


    async def assistant_response(self, query: str) -> dict:
        try:
            response = await self.llm_service.assistant_response(query)
            if not isinstance(response, dict):
                logger.error(f"Invalid response type: {type(response)}")
                raise ValueError("LLM returned invalid response")
            if response.get("type") not in ["diagram_spec", "clarification", "explanation"]:
                logger.error(f"Invalid response type: {response.get('type')}")
                raise ValueError("Invalid response type")
            if response["type"] == "diagram_spec":
                content = response["content"]
                if not content.get("nodes") or not content.get("connections"):
                    logger.error("LLM returned empty diagram specification")
                    raise ValueError("LLM returned empty diagram specification")
                output_path = self.diagram_tool.create_diagram(
                    name=content["name"],
                    nodes=content["nodes"],
                    connections=content["connections"]
                )
                response["content"]["image_path"] = output_path
            return response
        except Exception as e:
            logger.error(f"Assistant response error: {str(e)}")
            raise ValueError(f"Assistant response failed: {str(e)}")
        