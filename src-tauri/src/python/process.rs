use std::process::{Child, Command, Stdio};
use std::sync::Arc;
use tokio::sync::Mutex;
use tokio::time::{sleep, Duration, timeout};
use reqwest::Client;
use serde_json::Value;
use crate::utils::config::AppConfig;
use crate::utils::error::{AppError, AppResult};
use crate::python::communication::PythonResponse;

pub struct PythonProcessManager {
    config: AppConfig,
    process: Arc<Mutex<Option<Child>>>,
    client: Client,
    is_running: Arc<Mutex<bool>>,
}

impl PythonProcessManager {
    pub fn new(config: AppConfig) -> Self {
        Self {
            config,
            process: Arc::new(Mutex::new(None)),
            client: Client::new(),
            is_running: Arc::new(Mutex::new(false)),
        }
    }

    pub async fn start(&self) -> AppResult<()> {
        let mut is_running = self.is_running.lock().await;
        if *is_running {
            return Ok(());
        }

        log::info!("Starting Python FastAPI backend...");
        
        // Build the command to start the Python backend
        let mut cmd = Command::new(&self.config.python_executable);
        cmd.arg("fastapi_backend.py")
           .current_dir(&self.config.python_backend_path)
           .stdout(Stdio::piped())
           .stderr(Stdio::piped())
           .env("PYTHONPATH", &self.config.python_backend_path);

        // Spawn the process
        let child = cmd.spawn()
            .map_err(|e| AppError::python_process_error(
                format!("Failed to spawn Python process: {}", e)
            ))?;

        // Store the process
        let mut process = self.process.lock().await;
        *process = Some(child);
        *is_running = true;

        // Wait for the backend to be ready
        self.wait_for_backend_ready().await?;

        log::info!("Python FastAPI backend started successfully");
        Ok(())
    }

    pub async fn stop(&self) -> AppResult<()> {
        let mut is_running = self.is_running.lock().await;
        if !*is_running {
            return Ok(());
        }

        log::info!("Stopping Python FastAPI backend...");

        let mut process = self.process.lock().await;
        if let Some(mut child) = process.take() {
            // Try graceful shutdown first
            if let Err(e) = child.kill() {
                log::warn!("Failed to kill Python process gracefully: {}", e);
            }
            
            // Wait for process to exit
            let _ = child.wait();
        }

        *is_running = false;
        log::info!("Python FastAPI backend stopped");
        Ok(())
    }

    pub async fn is_running(&self) -> bool {
        let is_running = self.is_running.lock().await;
        *is_running
    }

    pub async fn send_command(&self, command_type: &str, data: Value) -> AppResult<PythonResponse> {
        // Ensure backend is running
        if !self.is_running().await {
            self.start().await?;
        }

        // Build the request URL based on command type
        let url = self.get_endpoint_url(command_type)?;
        
        // Create the request body
        let request_body = serde_json::json!({
            "command_type": command_type,
            "data": data
        });

        // Send the request with timeout
        let response = timeout(
            Duration::from_secs(self.config.task_timeout_seconds),
            self.client
                .post(&url)
                .json(&request_body)
                .send()
        ).await
        .map_err(|_| AppError::python_communication_error("Request timeout".to_string()))?
        .map_err(|e| AppError::python_communication_error(format!("HTTP request failed: {}", e)))?;

        // Parse the response
        let status = response.status();
        if status.is_success() {
            let response_data: PythonResponse = response.json().await
                .map_err(|e| AppError::python_communication_error(format!("Failed to parse response: {}", e)))?;
            Ok(response_data)
        } else {
            let error_text = response.text().await.unwrap_or_else(|_| "Unknown error".to_string());
            Err(AppError::python_communication_error(format!("Backend error ({}): {}", status, error_text)))
        }
    }

    async fn wait_for_backend_ready(&self) -> AppResult<()> {
        let health_url = self.config.get_health_check_url();
        let max_attempts = 30;
        let delay = Duration::from_secs(1);

        for attempt in 1..=max_attempts {
            match self.client.get(&health_url).send().await {
                Ok(response) => {
                    if response.status().is_success() {
                        log::info!("Backend is ready after {} attempts", attempt);
                        return Ok(());
                    }
                }
                Err(_) => {
                    // Backend not ready yet, continue waiting
                }
            }

            if attempt < max_attempts {
                sleep(delay).await;
            }
        }

        Err(AppError::python_process_error(
            format!("Backend failed to start within {} seconds", max_attempts)
        ))
    }

    fn get_endpoint_url(&self, command_type: &str) -> AppResult<String> {
        let base_url = self.config.get_backend_url();
        
        // Map command types to FastAPI endpoints
        let endpoint = match command_type {
            "get_models" => "/models",
            "get_model_info" => "/models/info",
            "switch_model" => "/models/switch",
            "load_model" => "/models/load",
            "get_lora_models" => "/models/lora",
            "generate_image" => "/generate",
            "submit_generation_task" => "/tasks/submit",
            "get_task_status" => "/tasks/status",
            "get_queue_stats" => "/tasks/queue/stats",
            "save_image" => "/images/save",
            "get_gallery_images" => "/gallery/images",
            "create_session" => "/sessions",
            "get_session" => "/sessions",
            "update_session" => "/sessions",
            "delete_session" => "/sessions",
            "get_session_history" => "/sessions/history",
            "set_preference" => "/preferences",
            "get_preferences" => "/preferences",
            "get_preference" => "/preferences",
            "get_health" => "/health",
            "get_system_status" => "/system/status",
            "get_auth_status" => "/auth/status",
            "cleanup_resources" => "/system/cleanup",
            "upload_model" => "/models/upload",
            "delete_model" => "/models",
            "get_image_metadata" => "/gallery/metadata",
            "delete_image" => "/gallery/images",
            "health_check" => "/health",
            _ => return Err(AppError::python_communication_error(
                format!("Unknown command type: {}", command_type)
            )),
        };

        Ok(format!("{}{}", base_url, endpoint))
    }

    pub async fn restart(&self) -> AppResult<()> {
        self.stop().await?;
        sleep(Duration::from_secs(2)).await;
        self.start().await
    }
}

impl Drop for PythonProcessManager {
    fn drop(&mut self) {
        // Note: This is a sync context, so we can't use async operations here
        // The process will be cleaned up when the application exits
        log::info!("PythonProcessManager is being dropped");
    }
}