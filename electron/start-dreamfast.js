const { spawn } = require('child_process');
const path = require('path');

function startDreamfast() {
  console.log('Starting DreamFast services...');
  
  const backendScript = path.join(__dirname, '..', 'backend', 'scripts', 'start_fullstack.py');
  
  // Start the full-stack DreamFast application
  const dreamfastProcess = spawn('python3', [backendScript], {
    cwd: path.join(__dirname, '..'),
    stdio: 'inherit'
  });
  
  dreamfastProcess.on('close', (code) => {
    console.log(`DreamFast process exited with code ${code}`);
  });
  
  return dreamfastProcess;
}

if (require.main === module) {
  startDreamfast();
}

module.exports = { startDreamfast };
