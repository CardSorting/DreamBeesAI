const { app, BrowserWindow, ipcMain, shell } = require('electron');
const path = require('path');
const { spawn, exec } = require('child_process');
const kill = require('tree-kill');
const portfinder = require('portfinder');
const fs = require('fs-extra');

let mainWindow;
let backendProcess;
let frontendProcess;
let backendPort = 8000;
let frontendPort = 3000;

function createWindow() {
  mainWindow = new BrowserWindow({
    width: 1400,
    height: 900,
    webPreferences: {
      nodeIntegration: false,
      contextIsolation: true,
      preload: path.join(__dirname, 'preload.js')
    },
    icon: path.join(__dirname, 'assets/icon.png'), // Add your app icon
    title: 'DreamFast-Desktop-Simple',
    show: false,
    minWidth: 1200,
    minHeight: 800
  });

  // Start DreamFast services
  startDreamfastServices();

  // Load the app once services are ready
  setTimeout(() => {
    mainWindow.loadURL(`http://localhost:${frontendPort}`);
    mainWindow.show();
  }, 10000); // Give more time for both services to start

  mainWindow.on('closed', () => {
    mainWindow = null;
  });

  // Handle external links
  mainWindow.webContents.setWindowOpenHandler(({ url }) => {
    shell.openExternal(url);
    return { action: 'deny' };
  });
}

async function startDreamfastServices() {
  try {
    // Find available ports
    backendPort = await portfinder.getPortPromise({ port: 8000 });
    frontendPort = await portfinder.getPortPromise({ port: 3000 });
    
    console.log(`Starting DreamFast services...`);
    console.log(`Backend will be on port ${backendPort}`);
    console.log(`Frontend will be on port ${frontendPort}`);
    
    // Start Python backend
    await startPythonBackend();
    
    // Wait a moment for backend to start
    await new Promise(resolve => setTimeout(resolve, 5000));
    
    // Start React frontend
    await startReactFrontend();
    
  } catch (error) {
    console.error('Failed to start DreamFast services:', error);
  }
}

async function startPythonBackend() {
  try {
    const backendScript = path.join(__dirname, '..', 'backend', 'scripts', 'start_fastapi.py');
    
    // Check if Python script exists
    if (!await fs.pathExists(backendScript)) {
      throw new Error(`Backend script not found: ${backendScript}`);
    }
    
    console.log(`Starting Python backend on port ${backendPort}...`);
    
    // Start Python backend with custom port
    backendProcess = spawn('python3', [
      backendScript,
      '--host', '127.0.0.1',
      '--port', backendPort.toString(),
      '--log-level', 'info'
    ], {
      cwd: path.join(__dirname, '..'),
      stdio: 'pipe'
    });

    backendProcess.stdout.on('data', (data) => {
      console.log(`Backend: ${data}`);
    });

    backendProcess.stderr.on('data', (data) => {
      console.error(`Backend Error: ${data}`);
    });

    backendProcess.on('close', (code) => {
      console.log(`Backend process exited with code ${code}`);
    });

  } catch (error) {
    console.error('Failed to start Python backend:', error);
  }
}

async function startReactFrontend() {
  try {
    const frontendDir = path.join(__dirname, '..', 'frontend');
    
    // Check if frontend directory exists
    if (!await fs.pathExists(frontendDir)) {
      throw new Error(`Frontend directory not found: ${frontendDir}`);
    }
    
    // Check if node_modules exists, install if not
    const nodeModulesPath = path.join(frontendDir, 'node_modules');
    if (!await fs.pathExists(nodeModulesPath)) {
      console.log('Installing frontend dependencies...');
      await installFrontendDependencies(frontendDir);
    }
    
    console.log(`Starting React frontend on port ${frontendPort}...`);
    
    // Start React frontend with custom port
    frontendProcess = spawn('npm', ['run', 'dev', '--', '--port', frontendPort.toString()], {
      cwd: frontendDir,
      stdio: 'pipe'
    });

    frontendProcess.stdout.on('data', (data) => {
      console.log(`Frontend: ${data}`);
    });

    frontendProcess.stderr.on('data', (data) => {
      console.error(`Frontend Error: ${data}`);
    });

    frontendProcess.on('close', (code) => {
      console.log(`Frontend process exited with code ${code}`);
    });

  } catch (error) {
    console.error('Failed to start React frontend:', error);
  }
}

async function installFrontendDependencies(frontendDir) {
  return new Promise((resolve, reject) => {
    const installProcess = spawn('npm', ['install'], {
      cwd: frontendDir,
      stdio: 'pipe'
    });

    installProcess.stdout.on('data', (data) => {
      console.log(`npm install: ${data}`);
    });

    installProcess.stderr.on('data', (data) => {
      console.error(`npm install error: ${data}`);
    });

    installProcess.on('close', (code) => {
      if (code === 0) {
        console.log('Frontend dependencies installed successfully');
        resolve();
      } else {
        reject(new Error(`npm install failed with code ${code}`));
      }
    });
  });
}

function cleanup() {
  console.log('Cleaning up DreamFast processes...');
  
  if (backendProcess) {
    console.log('Stopping Python backend...');
    kill(backendProcess.pid, 'SIGTERM', (err) => {
      if (err) {
        console.error('Error killing backend process:', err);
      }
    });
  }
  
  if (frontendProcess) {
    console.log('Stopping React frontend...');
    kill(frontendProcess.pid, 'SIGTERM', (err) => {
      if (err) {
        console.error('Error killing frontend process:', err);
      }
    });
  }
}

app.whenReady().then(createWindow);

app.on('window-all-closed', () => {
  cleanup();
  if (process.platform !== 'darwin') {
    app.quit();
  }
});

app.on('activate', () => {
  if (BrowserWindow.getAllWindows().length === 0) {
    createWindow();
  }
});

app.on('before-quit', () => {
  cleanup();
});

// IPC handlers
ipcMain.handle('get-app-version', () => {
  return app.getVersion();
});

ipcMain.handle('get-service-status', () => {
  return {
    backend: {
      running: backendProcess && !backendProcess.killed,
      port: backendPort
    },
    frontend: {
      running: frontendProcess && !frontendProcess.killed,
      port: frontendPort
    }
  };
});

ipcMain.handle('restart-services', async () => {
  try {
    cleanup();
    await new Promise(resolve => setTimeout(resolve, 2000));
    await startDreamfastServices();
    return { success: true };
  } catch (error) {
    return { success: false, error: error.message };
  }
});
