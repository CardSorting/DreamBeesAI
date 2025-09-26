const { contextBridge, ipcRenderer } = require('electron');

contextBridge.exposeInMainWorld('electronAPI', {
  getAppVersion: () => ipcRenderer.invoke('get-app-version'),
  getServiceStatus: () => ipcRenderer.invoke('get-service-status'),
  restartServices: () => ipcRenderer.invoke('restart-services'),
  platform: process.platform,
  arch: process.arch
});
