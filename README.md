# 2D to 3D Converter

A Windows desktop application that converts 2D images to 3D models using AI (TripoSR).

## Features

- 📷 Upload any image (JPG, PNG, WebP)
- 🤖 AI-powered 2D to 3D conversion
- 🎨 Beautiful dark UI with 3D preview
- 🔄 Interactive 3D viewer (rotate, zoom)
- 💾 Export to OBJ format

## Requirements

- Windows 10/11
- Python 3.8+
- NVIDIA GPU (recommended for faster conversion)

## Setup

### 1. Install Node.js dependencies

```bash
cd 2d-to-3d-app
npm install
```

### 2. Install Python dependencies

```bash
cd server
pip install -r requirements.txt
```

**Optional: For faster 3D generation, install TripoSR:**
```bash
pip install tripsr
```

### 3. Run the application

```bash
npm start
```

The app will:
1. Launch the Electron window
2. Start the Python backend server
3. Open the converter UI

## Usage

1. Click the drop zone or "Browse" to select an image
2. Click "Convert to 3D"
3. Wait 1-2 minutes for the AI to generate the model
4. Use mouse to rotate/zoom the 3D preview
5. Click "Download .OBJ" to save

## Building for Windows

```bash
npm run build
```

This creates an `.exe` installer in the `dist` folder.

## How It Works

1. **Frontend (Electron)**: Handles image selection, displays 3D viewer using Three.js
2. **Backend (FastAPI)**: Runs the ML model inference
3. **ML Model**: Uses TripoSR (or fallback) to convert 2D → 3D

## Tech Stack

- **Frontend**: Electron, Three.js
- **Backend**: Python, FastAPI
- **ML Model**: TripoSR (Neural 3D reconstruction)

## Troubleshooting

**Python server not starting?**
```bash
cd server
python -m uvicorn main:app --host 127.0.0.1 --port 8000
```

**No NVIDIA GPU?**
The fallback method will work but will be slower.

## License

MIT
