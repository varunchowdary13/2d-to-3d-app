const { contextBridge, ipcRenderer } = require('electron');

contextBridge.exposeInMainWorld('electronAPI', {
  selectImage: () => ipcRenderer.invoke('select-image'),
  convertTo3D: (imagePath) => ipcRenderer.invoke('convert-to-3d', imagePath),
  getModelPath: (filename) => ipcRenderer.invoke('get-model-path', filename)
});
