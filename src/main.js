const { app, BrowserWindow, ipcMain, dialog } = require('electron');
const path = require('path');
const { spawn, exec } = require('child_process');
const log = require('electron-log');

log.initialize();
log.info('App starting...');

let mainWindow;
let pythonProcess;

function createWindow() {
  mainWindow = new BrowserWindow({
    width: 1200,
    height: 800,
    minWidth: 800,
    minHeight: 600,
    backgroundColor: '#0a0a0f',
    webPreferences: {
      nodeIntegration: false,
      contextIsolation: true,
      preload: path.join(__dirname, 'preload.js')
    },
    frame: true,
    show: false
  });

  mainWindow.loadFile(path.join(__dirname, 'src', 'index.html'));

  mainWindow.once('ready-to-show', () => {
    mainWindow.show();
    log.info('Window shown');
  });

  mainWindow.on('closed', () => {
    mainWindow = null;
  });
}

function startPythonServer() {
  const serverPath = app.isPackaged 
    ? path.join(process.resourcesPath, 'server')
    : path.join(__dirname, 'server');

  log.info('Starting Python server from:', serverPath);

  pythonProcess = spawn('python', ['-m', 'uvicorn', 'main:app', '--host', '127.0.0.1', '--port', '8000'], {
    cwd: serverPath,
    stdio: 'pipe'
  });

  pythonProcess.stdout.on('data', (data) => {
    log.info('Python:', data.toString());
  });

  pythonProcess.stderr.on('data', (data) => {
    log.error('Python Error:', data.toString());
  });

  pythonProcess.on('close', (code) => {
    log.info('Python process exited with code:', code);
  });
}

app.whenReady().then(() => {
  log.info('App ready');
  createWindow();
  startPythonServer();
});

app.on('window-all-closed', () => {
  if (pythonProcess) {
    pythonProcess.kill();
  }
  if (process.platform !== 'darwin') {
    app.quit();
  }
});

app.on('activate', () => {
  if (mainWindow === null) {
    createWindow();
  }
});

// IPC Handlers
ipcMain.handle('select-image', async () => {
  const result = await dialog.showOpenDialog(mainWindow, {
    properties: ['openFile'],
    filters: [
      { name: 'Images', extensions: ['jpg', 'jpeg', 'png', 'webp'] }
    ]
  });
  
  if (!result.canceled && result.filePaths.length > 0) {
    return result.filePaths[0];
  }
  return null;
});

ipcMain.handle('convert-to-3d', async (event, imagePath) => {
  return new Promise((resolve, reject) => {
    const requestBody = JSON.stringify({ image_path: imagePath });
    
    const curl = spawn('curl', [
      '-X', 'POST',
      'http://127.0.0.1:8000/convert',
      '-H', 'Content-Type: application/json',
      '-d', requestBody
    ]);

    let output = '';
    curl.stdout.on('data', (data) => { output += data.toString(); });
    curl.stderr.on('data', (data) => { log.error('Curl:', data.toString()); });
    
    curl.on('close', (code) => {
      if (code === 0) {
        try {
          const result = JSON.parse(output);
          resolve(result);
        } catch (e) {
          reject(new Error('Invalid response'));
        }
      } else {
        reject(new Error('Conversion failed'));
      }
    });
  });
});

ipcMain.handle('get-model-path', async (event, filename) => {
  const serverPath = app.isPackaged 
    ? path.join(process.resourcesPath, 'server', 'outputs')
    : path.join(__dirname, 'server', 'outputs');
  return path.join(serverPath, filename);
});
