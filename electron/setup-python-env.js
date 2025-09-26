const { spawn } = require('child_process');
const path = require('path');
const fs = require('fs-extra');

async function setupPythonEnvironment() {
  console.log('Setting up Python environment for DreamFast...');
  
  const backendPath = path.join(__dirname, '..', 'backend');
  const requirementsPath = path.join(backendPath, 'config', 'requirements.txt');
  
  try {
    // Check if requirements.txt exists
    if (!await fs.pathExists(requirementsPath)) {
      throw new Error('requirements.txt not found');
    }
    
    console.log('Installing Python dependencies...');
    
    // Install Python dependencies
    const installProcess = spawn('pip3', ['install', '-r', requirementsPath], {
      cwd: backendPath,
      stdio: 'inherit'
    });
    
    installProcess.on('close', (code) => {
      if (code === 0) {
        console.log('Python dependencies installed successfully');
      } else {
        console.error(`Failed to install Python dependencies. Exit code: ${code}`);
      }
    });
    
  } catch (error) {
    console.error('Error setting up Python environment:', error);
  }
}

if (require.main === module) {
  setupPythonEnvironment();
}

module.exports = { setupPythonEnvironment };
