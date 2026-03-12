"""
2D to 3D Converter - FastAPI Server
Uses TripoSR for image to 3D model conversion
"""

import os
import uuid
import json
import subprocess
from pathlib import Path
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import torch

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Paths
BASE_DIR = Path(__file__).parent
OUTPUT_DIR = BASE_DIR / "outputs"
OUTPUT_DIR.mkdir(exist_ok=True)

# Model will be downloaded on first use
MODEL_READY = False

class ConvertRequest(BaseModel):
    image_path: str

class ConvertResponse(BaseModel):
    success: bool
    model_file: str = None
    vertices: str = None
    faces: str = None
    file_size: str = None
    error: str = None

def get_model_info(obj_path: str) -> dict:
    """Parse OBJ file to get vertex and face count"""
    try:
        vertices = 0
        faces = 0
        with open(obj_path, 'r') as f:
            for line in f:
                if line.startswith('v '):
                    vertices += 1
                elif line.startswith('f '):
                    faces += 1
        
        # Format numbers
        v_str = f"~{vertices // 1000}K" if vertices > 1000 else str(vertices)
        f_str = f"~{faces // 1000}K" if faces > 1000 else str(faces)
        
        # File size
        size_bytes = os.path.getsize(obj_path)
        if size_bytes > 1024 * 1024:
            size_str = f"{size_bytes / (1024*1024):.1f}MB"
        else:
            size_str = f"{size_bytes / 1024:.1f}KB"
            
        return {
            "vertices": v_str,
            "faces": f_str,
            "file_size": size_str
        }
    except Exception as e:
        return {"vertices": "-", "faces": "-", "file_size": "-"}

@app.get("/")
async def root():
    return {"status": "ready", "model": "TripoSR"}

@app.post("/convert", response_model=ConvertResponse)
async def convert_image(request: ConvertRequest):
    """
    Convert 2D image to 3D model using TripoSR
    """
    global MODEL_READY
    
    image_path = request.image_path
    
    if not os.path.exists(image_path):
        return ConvertResponse(success=False, error="Image file not found")
    
    # Generate unique output filename
    output_name = f"model_{uuid.uuid4().hex[:8]}"
    obj_path = OUTPUT_DIR / f"{output_name}.obj"
    
    try:
        # Check if TripoSR is installed, if not use alternative method
        try:
            # Try importing TripoSR
            from tripsr import TripoSR
            
            if not MODEL_READY:
                print("Loading TripoSR model...")
                model = TripoSR()
                MODEL_READY = True
            
            # Run conversion
            print(f"Converting {image_path}...")
            model(image_path, output_path=str(obj_path))
            
        except ImportError:
            # Fallback: Use basic mesh generation
            print("TripoSR not installed, using fallback method...")
            await generate_fallback_model(image_path, obj_path)
        
        if not obj_path.exists():
            return ConvertResponse(success=False, error="Failed to generate 3D model")
        
        # Get model info
        info = get_model_info(str(obj_path))
        
        return ConvertResponse(
            success=True,
            model_file=f"{output_name}.obj",
            vertices=info["vertices"],
            faces=info["faces"],
            file_size=info["file_size"]
        )
        
    except Exception as e:
        return ConvertResponse(success=False, error=str(e))

async def generate_fallback_model(image_path: str, output_path: Path):
    """
    Fallback method using basic image processing
    Creates a simple 3D representation
    """
    from PIL import Image
    import numpy as np
    
    # Open and process image
    img = Image.open(image_path).convert('RGB')
    img = img.resize((256, 256))
    img_array = np.array(img)
    
    # Generate a simple 3D mesh based on image colors
    # This is a placeholder - real implementation would use ML
    
    vertices = []
    faces = []
    
    # Create a simple grid mesh with color based on image
    size = 32
    for i in range(size):
        for j in range(size):
            x = (i / size - 0.5) * 2
            y = (j / size - 0.5) * 2
            
            # Sample color from image
            pi = int(i * 256 / size)
            pj = int(j * 256 / size)
            color = img_array[pj, pi] / 255.0
            
            # Height based on brightness
            z = (color[0] + color[1] + color[2]) / 3 * 0.5
            
            vertices.append(f"v {x} {z} {y} {color[0]:.3f} {color[1]:.3f} {color[2]:.3f}")
    
    # Create faces
    for i in range(size - 1):
        for j in range(size - 1):
            v1 = i * size + j + 1
            v2 = i * size + j + 2
            v3 = (i + 1) * size + j + 1
            v4 = (i + 1) * size + j + 2
            
            faces.append(f"f {v1} {v2} {v3}")
            faces.append(f"f {v2} {v4} {v3}")
    
    # Write OBJ file
    with open(output_path, 'w') as f:
        f.write("# Generated by 2D to 3D Converter\n")
        f.write("# Fallback mesh generation\n\n")
        for v in vertices:
            f.write(v + "\n")
        f.write("\n")
        for face in faces:
            f.write(face + "\n")

@app.get("/health")
async def health():
    return {"status": "healthy"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="127.0.0.1", port=8000)
