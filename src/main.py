from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from src.models.requests import DiagramRequest, AssistantRequest
from src.services.diagram_service import DiagramService
from src.utils.logger import logger
from src.utils.cleanup import cleanup_temp_file
import os
import asyncio

app = FastAPI(title="Diagram API Service")


@app.get("/")
async def root():
    return {"message": "Diagram API is running"}


@app.post("/generate-diagram", response_class=FileResponse)
async def generate_diagram(request: DiagramRequest):
    try:
        diagram_service = DiagramService()
        output_path = await diagram_service.generate_diagram(request.description)
        if not os.path.exists(output_path):
            raise HTTPException(status_code=500, detail="Diagram generation failed")

        response = FileResponse(
            path=output_path,
            media_type="image/png",
            filename="diagram.png"
        )
        asyncio.create_task(cleanup_temp_file(output_path))
        return response
    except Exception as e:
        logger.error(f"Error generating diagram: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/assistant", response_class=FileResponse)
async def assistant(request: AssistantRequest):
    try:
        diagram_service = DiagramService()
        response = await diagram_service.assistant_response(request.query)
        if response["type"] != "diagram_spec":
            raise ValueError(f"Expected diagram_spec, got {response['type']}")
        output_path = response["content"]["image_path"]
        if not os.path.exists(output_path):
            raise ValueError("Diagram file not created")
        response = FileResponse(
            path=output_path,
            media_type="image/png",
            filename="diagram.png"
        )
        asyncio.create_task(cleanup_temp_file(output_path))
        return response
    except ValueError as e:
        logger.error(f"Validation error in assistant endpoint: {str(e)}")
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        logger.error(f"Internal error in assistant endpoint: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))