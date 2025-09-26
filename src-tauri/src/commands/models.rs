use serde::{Deserialize, Serialize};
use tauri::State;
use crate::python::process::PythonProcessManager;
use crate::commands::ApiResponse;

#[derive(Debug, Serialize, Deserialize)]
pub struct ModelInfo {
    pub name: String,
    pub path: String,
    pub size_gb: f64,
    pub architecture: String,
    pub is_fallback: bool,
    pub recommended_resolutions: Vec<Resolution>,
    pub recommended_cfg: CfgRange,
    pub recommended_steps: StepsRange,
    pub recommended_samplers: Vec<String>,
}

#[derive(Debug, Serialize, Deserialize)]
pub struct Resolution {
    pub label: String,
    pub width: u32,
    pub height: u32,
}

#[derive(Debug, Serialize, Deserialize)]
pub struct CfgRange {
    pub min: f32,
    pub max: f32,
    pub default: f32,
}

#[derive(Debug, Serialize, Deserialize)]
pub struct StepsRange {
    pub min: u32,
    pub max: u32,
    pub default: u32,
}

#[derive(Debug, Serialize, Deserialize)]
pub struct ModelsResponse {
    pub success: bool,
    pub models: std::collections::HashMap<String, ModelInfo>,
    pub model_count: usize,
    pub architectures: Vec<String>,
}

#[derive(Debug, Serialize, Deserialize)]
pub struct ModelSwitchRequest {
    pub model_name: String,
}

#[derive(Debug, Serialize, Deserialize)]
pub struct ModelSwitchResponse {
    pub success: bool,
    pub message: String,
    pub task_id: Option<String>,
    pub status: String,
}

#[derive(Debug, Serialize, Deserialize)]
pub struct ModelLoadResponse {
    pub success: bool,
    pub message: String,
    pub task_id: Option<String>,
    pub status: String,
}

#[derive(Debug, Serialize, Deserialize)]
pub struct LoRAModelsResponse {
    pub success: bool,
    pub lora_models: std::collections::HashMap<String, LoRAModelInfo>,
    pub lora_count: usize,
    pub message: Option<String>,
}

#[derive(Debug, Serialize, Deserialize)]
pub struct LoRAModelInfo {
    pub name: String,
    pub path: String,
    pub trigger_word: String,
    pub description: String,
    pub size_mb: f64,
    pub is_favorite: bool,
    pub scale_range: LoRAScaleRange,
}

#[derive(Debug, Serialize, Deserialize)]
pub struct LoRAScaleRange {
    pub min: f32,
    pub max: f32,
    pub default: f32,
}

#[tauri::command]
pub async fn get_models(
    python_manager: State<'_, PythonProcessManager>,
) -> Result<ApiResponse<ModelsResponse>, String> {
    log::info!("Getting available models");
    
    match python_manager.send_command("get_models", serde_json::Value::Null).await {
        Ok(response) => {
            if response.success {
                let models_response: ModelsResponse = serde_json::from_value(
                    response.data.unwrap_or(serde_json::Value::Null)
                ).unwrap_or_else(|_| ModelsResponse {
                    success: false,
                    models: std::collections::HashMap::new(),
                    model_count: 0,
                    architectures: vec![],
                });
                Ok(ApiResponse::success(models_response))
            } else {
                Ok(ApiResponse::error(response.error.unwrap_or("Unknown error".to_string())))
            }
        }
        Err(e) => {
            log::error!("Failed to get models: {}", e);
            Ok(ApiResponse::error(e.to_string()))
        }
    }
}

#[tauri::command]
pub async fn get_model_info(
    model_name: String,
    python_manager: State<'_, PythonProcessManager>,
) -> Result<ApiResponse<ModelInfo>, String> {
    log::info!("Getting model info for: {}", model_name);
    
    let request = serde_json::json!({ "model_name": model_name });
    
    match python_manager.send_command("get_model_info", request).await {
        Ok(response) => {
            if response.success {
                let model_info: ModelInfo = serde_json::from_value(
                    response.data.unwrap_or(serde_json::Value::Null)
                ).unwrap_or_else(|_| ModelInfo {
                    name: "unknown".to_string(),
                    path: "".to_string(),
                    size_gb: 0.0,
                    architecture: "unknown".to_string(),
                    is_fallback: false,
                    recommended_resolutions: vec![],
                    recommended_cfg: CfgRange { min: 1.0, max: 20.0, default: 7.0 },
                    recommended_steps: StepsRange { min: 1, max: 150, default: 20 },
                    recommended_samplers: vec![],
                });
                Ok(ApiResponse::success(model_info))
            } else {
                Ok(ApiResponse::error(response.error.unwrap_or("Unknown error".to_string())))
            }
        }
        Err(e) => {
            log::error!("Failed to get model info: {}", e);
            Ok(ApiResponse::error(e.to_string()))
        }
    }
}

#[tauri::command]
pub async fn get_lora_models(
    python_manager: State<'_, PythonProcessManager>,
) -> Result<ApiResponse<LoRAModelsResponse>, String> {
    log::info!("Getting LoRA models");
    
    match python_manager.send_command("get_lora_models", serde_json::Value::Null).await {
        Ok(response) => {
            if response.success {
                let lora_response: LoRAModelsResponse = serde_json::from_value(
                    response.data.unwrap_or(serde_json::Value::Null)
                ).unwrap_or_else(|_| LoRAModelsResponse {
                    success: false,
                    lora_models: std::collections::HashMap::new(),
                    lora_count: 0,
                    message: Some("Failed to parse response".to_string()),
                });
                Ok(ApiResponse::success(lora_response))
            } else {
                Ok(ApiResponse::error(response.error.unwrap_or("Unknown error".to_string())))
            }
        }
        Err(e) => {
            log::error!("Failed to get LoRA models: {}", e);
            Ok(ApiResponse::error(e.to_string()))
        }
    }
}

#[tauri::command]
pub async fn switch_model(
    request: ModelSwitchRequest,
    python_manager: State<'_, PythonProcessManager>,
) -> Result<ApiResponse<ModelSwitchResponse>, String> {
    log::info!("Switching to model: {}", request.model_name);
    
    let request_data = serde_json::to_value(&request)
        .map_err(|e| format!("Failed to serialize request: {}", e))?;
    
    match python_manager.send_command("switch_model", request_data).await {
        Ok(response) => {
            if response.success {
                let switch_response: ModelSwitchResponse = serde_json::from_value(
                    response.data.unwrap_or(serde_json::Value::Null)
                ).unwrap_or_else(|_| ModelSwitchResponse {
                    success: false,
                    message: "Failed to parse response".to_string(),
                    task_id: None,
                    status: "error".to_string(),
                });
                Ok(ApiResponse::success(switch_response))
            } else {
                Ok(ApiResponse::error(response.error.unwrap_or("Unknown error".to_string())))
            }
        }
        Err(e) => {
            log::error!("Failed to switch model: {}", e);
            Ok(ApiResponse::error(e.to_string()))
        }
    }
}

#[tauri::command]
pub async fn load_model(
    model_name: Option<String>,
    python_manager: State<'_, PythonProcessManager>,
) -> Result<ApiResponse<ModelLoadResponse>, String> {
    log::info!("Loading model: {:?}", model_name);
    
    let request_data = serde_json::json!({ "model_name": model_name });
    
    match python_manager.send_command("load_model", request_data).await {
        Ok(response) => {
            if response.success {
                let load_response: ModelLoadResponse = serde_json::from_value(
                    response.data.unwrap_or(serde_json::Value::Null)
                ).unwrap_or_else(|_| ModelLoadResponse {
                    success: false,
                    message: "Failed to parse response".to_string(),
                    task_id: None,
                    status: "error".to_string(),
                });
                Ok(ApiResponse::success(load_response))
            } else {
                Ok(ApiResponse::error(response.error.unwrap_or("Unknown error".to_string())))
            }
        }
        Err(e) => {
            log::error!("Failed to load model: {}", e);
            Ok(ApiResponse::error(e.to_string()))
        }
    }
}

#[tauri::command]
pub async fn upload_model(
    file_path: String,
    model_type: String,
    python_manager: State<'_, PythonProcessManager>,
) -> Result<ApiResponse<serde_json::Value>, String> {
    log::info!("Uploading model: {} type: {}", file_path, model_type);
    
    let request_data = serde_json::json!({ 
        "file_path": file_path,
        "model_type": model_type
    });
    
    match python_manager.send_command("upload_model", request_data).await {
        Ok(response) => {
            if response.success {
                Ok(ApiResponse::success(response.data.unwrap_or(serde_json::Value::Null)))
            } else {
                Ok(ApiResponse::error(response.error.unwrap_or("Unknown error".to_string())))
            }
        }
        Err(e) => {
            log::error!("Failed to upload model: {}", e);
            Ok(ApiResponse::error(e.to_string()))
        }
    }
}

#[tauri::command]
pub async fn delete_model(
    model_name: String,
    python_manager: State<'_, PythonProcessManager>,
) -> Result<ApiResponse<serde_json::Value>, String> {
    log::info!("Deleting model: {}", model_name);
    
    let request_data = serde_json::json!({ "model_name": model_name });
    
    match python_manager.send_command("delete_model", request_data).await {
        Ok(response) => {
            if response.success {
                Ok(ApiResponse::success(response.data.unwrap_or(serde_json::Value::Null)))
            } else {
                Ok(ApiResponse::error(response.error.unwrap_or("Unknown error".to_string())))
            }
        }
        Err(e) => {
            log::error!("Failed to delete model: {}", e);
            Ok(ApiResponse::error(e.to_string()))
        }
    }
}
