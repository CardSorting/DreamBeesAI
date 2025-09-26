const { spawn } = require('child_process');
const path = require('path');
const fs = require('fs-extra');

async function installPythonDependencies() {
  console.log('Installing Python dependencies for DreamFast...');
  
  const backendPath = path.join(__dirname, '..', 'backend');
  const requirementsPath = path.join(backendPath, 'config', 'requirements.txt');
  
  try {
    // Check if requirements.txt exists
    if (!await fs.pathExists(requirementsPath)) {
      throw new Error('requirements.txt not found');
    }
    
    console.log('Installing Python dependencies from requirements.txt...');
    
    return new Promise((resolve, reject) => {
      const installProcess = spawn('pip3', ['install', '-r', requirementsPath], {
        cwd: backendPath,
        stdio: 'pipe'
      });
      
      installProcess.stdout.on('data', (data) => {
        console.log(`pip: ${data}`);
      });
      
      installProcess.stderr.on('data', (data) => {
        console.error(`pip error: ${data}`);
      });
      
      installProcess.on('close', (code) => {
        if (code === 0) {
          console.log('Python dependencies installed successfully');
          resolve();
        } else {
          reject(new Error(`pip install failed with code ${code}`));
        }
      });
    });
    
  } catch (error) {
    console.error('Error installing Python dependencies:', error);
    throw error;
  }
}

if (require.main === module) {
  installPythonDependencies().catch(console.error);
}

module.exports = { installPythonDependencies };
