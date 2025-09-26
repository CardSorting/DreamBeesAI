use serde::{Deserialize, Serialize};
use tauri::State;
use crate::python::process::PythonProcessManager;
use crate::commands::ApiResponse;

#[derive(Debug, Serialize, Deserialize)]
pub struct SystemStatus {
    pub status: String,
    pub pipeline_loaded: bool,
    pub current_model: Option<String>,
    pub memory_usage_mb: f64,
    pub available_models: u32,
    pub device: String,
    pub uptime_seconds: f64,
}

#[derive(Debug, Serialize, Deserialize)]
pub struct HealthCheck {
    pub status: String,
    pub pipeline_loaded: bool,
    pub current_model: Option<String>,
    pub memory_usage_mb: f64,
    pub available_models: u32,
    pub device: String,
    pub uptime_seconds: f64,
}

#[derive(Debug, Serialize, Deserialize)]
pub struct AuthStatus {
    pub authenticated: bool,
    pub method: String,
    pub message: String,
}

#[derive(Debug, Serialize, Deserialize)]
pub struct ModelUploadResponse {
    pub success: bool,
    pub message: Option<String>,
    pub model_name: Option<String>,
    pub model_path: Option<String>,
    pub model_type: Option<String>,
    pub file_size: Option<u64>,
    pub error: Option<String>,
}

#[derive(Debug, Serialize, Deserialize)]
pub struct ModelDeleteResponse {
    pub success: bool,
    pub message: Option<String>,
    pub deleted_path: Option<String>,
    pub error: Option<String>,
}

#[derive(Debug, Serialize, Deserialize)]
pub struct ImageMetadataResponse {
    pub success: bool,
    pub record: Option<serde_json::Value>,
    pub error: Option<String>,
}

#[tauri::command]
pub async fn health_check(
    python_manager: State<'_, PythonProcessManager>,
) -> Result<ApiResponse<HealthCheck>, String> {
    log::info!("Getting health status");
    
    match python_manager.send_command("health_check", serde_json::Value::Null).await {
        Ok(response) => {
            if response.success {
                let health_check: HealthCheck = serde_json::from_value(
                    response.data.unwrap_or(serde_json::Value::Null)
                ).unwrap_or_else(|_| HealthCheck {
                    status: "unknown".to_string(),
                    pipeline_loaded: false,
                    current_model: None,
                    memory_usage_mb: 0.0,
                    available_models: 0,
                    device: "unknown".to_string(),
                    uptime_seconds: 0.0,
                });
                Ok(ApiResponse::success(health_check))
            } else {
                Ok(ApiResponse::error(response.error.unwrap_or("Unknown error".to_string())))
            }
        }
        Err(e) => {
            log::error!("Failed to get health status: {}", e);
            Ok(ApiResponse::error(e.to_string()))
        }
    }
}

#[tauri::command]
pub async fn get_system_status(
    python_manager: State<'_, PythonProcessManager>,
) -> Result<ApiResponse<SystemStatus>, String> {
    log::info!("Getting system status");
    
    match python_manager.send_command("get_system_status", serde_json::Value::Null).await {
        Ok(response) => {
            if response.success {
                let system_status: SystemStatus = serde_json::from_value(
                    response.data.unwrap_or(serde_json::Value::Null)
                ).unwrap_or_else(|_| SystemStatus {
                    status: "unknown".to_string(),
                    pipeline_loaded: false,
                    current_model: None,
                    memory_usage_mb: 0.0,
                    available_models: 0,
                    device: "unknown".to_string(),
                    uptime_seconds: 0.0,
                });
                Ok(ApiResponse::success(system_status))
            } else {
                Ok(ApiResponse::error(response.error.unwrap_or("Unknown error".to_string())))
            }
        }
        Err(e) => {
            log::error!("Failed to get system status: {}", e);
            Ok(ApiResponse::error(e.to_string()))
        }
    }
}

#[tauri::command]
pub async fn get_auth_status(
    python_manager: State<'_, PythonProcessManager>,
) -> Result<ApiResponse<AuthStatus>, String> {
    log::info!("Getting auth status");
    
    match python_manager.send_command("get_auth_status", serde_json::Value::Null).await {
        Ok(response) => {
            if response.success {
                let auth_status: AuthStatus = serde_json::from_value(
                    response.data.unwrap_or(serde_json::Value::Null)
                ).unwrap_or_else(|_| AuthStatus {
                    authenticated: false,
                    method: "none".to_string(),
                    message: "unknown".to_string(),
                });
                Ok(ApiResponse::success(auth_status))
            } else {
                Ok(ApiResponse::error(response.error.unwrap_or("Unknown error".to_string())))
            }
        }
        Err(e) => {
            log::error!("Failed to get auth status: {}", e);
            Ok(ApiResponse::error(e.to_string()))
        }
    }
}

#[tauri::command]
pub async fn cleanup_resources(
    python_manager: State<'_, PythonProcessManager>,
) -> Result<ApiResponse<()>, String> {
    log::info!("Cleaning up resources");
    
    match python_manager.send_command("cleanup_resources", serde_json::Value::Null).await {
        Ok(response) => {
            if response.success {
                Ok(ApiResponse::success(()))
            } else {
                Ok(ApiResponse::error(response.error.unwrap_or("Unknown error".to_string())))
            }
        }
        Err(e) => {
            log::error!("Failed to cleanup resources: {}", e);
            Ok(ApiResponse::error(e.to_string()))
        }
    }
}

