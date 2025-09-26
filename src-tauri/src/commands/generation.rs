use serde::{Deserialize, Serialize};
use tauri::State;
use crate::python::process::PythonProcessManager;
use crate::commands::ApiResponse;

#[derive(Debug, Serialize, Deserialize)]
pub struct GenerationRequest {
    pub model: String,
    pub prompt: String,
    pub n: Option<u32>,
    pub size: Option<String>,
    pub response_format: Option<String>,
    pub quality: Option<String>,
    pub style: Option<String>,
    pub user: Option<String>,
    pub negative_prompt: Option<String>,
    pub num_inference_steps: Option<u32>,
    pub guidance_scale: Option<f32>,
    pub seed: Option<u32>,
    pub scheduler: Option<String>,
    pub lora_scale: Option<f32>,
    pub additional_lora_model: Option<String>,
    pub additional_lora_scale: Option<f32>,
}

#[derive(Debug, Serialize, Deserialize)]
pub struct GenerationResponse {
    pub created: u64,
    pub data: Vec<ImageData>,
    pub usage: Option<UsageStats>,
    pub metadata: Option<serde_json::Value>,
}

#[derive(Debug, Serialize, Deserialize)]
pub struct ImageData {
    pub url: Option<String>,
    pub b64_json: Option<String>,
    pub revised_prompt: Option<String>,
}

#[derive(Debug, Serialize, Deserialize)]
pub struct UsageStats {
    pub prompt_tokens: u32,
    pub completion_tokens: u32,
    pub total_tokens: u32,
}

#[derive(Debug, Serialize, Deserialize)]
pub struct TaskResponse {
    pub task_id: String,
    pub status: String,
    pub message: String,
    pub estimated_duration: String,
}

#[derive(Debug, Serialize, Deserialize)]
pub struct TaskStatus {
    pub task_id: String,
    pub state: String,
    pub result: Option<serde_json::Value>,
    pub info: Option<serde_json::Value>,
    pub progress: Option<u32>,
    pub message: Option<String>,
}

#[derive(Debug, Serialize, Deserialize)]
pub struct QueueStats {
    pub active_tasks: u32,
    pub pending_tasks: u32,
    pub total_queued: u32,
    pub queue_healthy: bool,
}

#[derive(Debug, Serialize, Deserialize)]
pub struct SaveImageRequest {
    pub image_data: String,
    pub filename: String,
}

#[derive(Debug, Serialize, Deserialize)]
pub struct SaveImageResponse {
    pub success: bool,
    pub url: Option<String>,
    pub message: Option<String>,
    pub error: Option<String>,
}

#[tauri::command]
pub async fn generate_image(
    request: GenerationRequest,
    python_manager: State<'_, PythonProcessManager>,
) -> Result<ApiResponse<GenerationResponse>, String> {
    log::info!("Generating image with prompt: {}", request.prompt);
    
    let request_data = serde_json::to_value(&request)
        .map_err(|e| format!("Failed to serialize request: {}", e))?;
    
    match python_manager.send_command("generate_image", request_data).await {
        Ok(response) => {
            if response.success {
                let generation_response: GenerationResponse = serde_json::from_value(
                    response.data.unwrap_or(serde_json::Value::Null)
                ).unwrap_or_else(|_| GenerationResponse {
                    created: 0,
                    data: vec![],
                    usage: None,
                    metadata: None,
                });
                Ok(ApiResponse::success(generation_response))
            } else {
                Ok(ApiResponse::error(response.error.unwrap_or("Unknown error".to_string())))
            }
        }
        Err(e) => {
            log::error!("Failed to generate image: {}", e);
            Ok(ApiResponse::error(format!("Failed to generate image: {}", e)))
        }
    }
}

#[tauri::command]
pub async fn submit_generation_task(
    request: GenerationRequest,
    python_manager: State<'_, PythonProcessManager>,
) -> Result<ApiResponse<TaskResponse>, String> {
    log::info!("Submitting generation task with prompt: {}", request.prompt);
    
    let request_data = serde_json::to_value(&request)
        .map_err(|e| format!("Failed to serialize request: {}", e))?;
    
    match python_manager.send_command("submit_generation_task", request_data).await {
        Ok(response) => {
            if response.success {
                let task_response: TaskResponse = serde_json::from_value(
                    response.data.unwrap_or(serde_json::Value::Null)
                ).unwrap_or_else(|_| TaskResponse {
                    task_id: "error".to_string(),
                    status: "error".to_string(),
                    message: "Failed to parse response".to_string(),
                    estimated_duration: "unknown".to_string(),
                });
                Ok(ApiResponse::success(task_response))
            } else {
                Ok(ApiResponse::error(response.error.unwrap_or("Unknown error".to_string())))
            }
        }
        Err(e) => {
            log::error!("Failed to submit generation task: {}", e);
            Ok(ApiResponse::error(format!("Failed to submit generation task: {}", e)))
        }
    }
}

#[tauri::command]
pub async fn get_task_status(
    task_id: String,
    python_manager: State<'_, PythonProcessManager>,
) -> Result<ApiResponse<TaskStatus>, String> {
    log::info!("Getting task status for: {}", task_id);
    
    let request_data = serde_json::json!({ "task_id": task_id });
    
    match python_manager.send_command("get_task_status", request_data).await {
        Ok(response) => {
            if response.success {
                let task_status: TaskStatus = serde_json::from_value(
                    response.data.unwrap_or(serde_json::Value::Null)
                ).unwrap_or_else(|_| TaskStatus {
                    task_id: "error".to_string(),
                    state: "error".to_string(),
                    result: None,
                    info: None,
                    progress: Some(0),
                    message: Some("Failed to parse response".to_string()),
                });
                Ok(ApiResponse::success(task_status))
            } else {
                Ok(ApiResponse::error(response.error.unwrap_or("Unknown error".to_string())))
            }
        }
        Err(e) => {
            log::error!("Failed to get task status: {}", e);
            Ok(ApiResponse::error(format!("Failed to get task status: {}", e)))
        }
    }
}

#[tauri::command]
pub async fn get_queue_stats(
    python_manager: State<'_, PythonProcessManager>,
) -> Result<ApiResponse<QueueStats>, String> {
    log::info!("Getting queue stats");
    
    match python_manager.send_command("get_queue_stats", serde_json::Value::Null).await {
        Ok(response) => {
            if response.success {
                let queue_stats: QueueStats = serde_json::from_value(
                    response.data.unwrap_or(serde_json::Value::Null)
                ).unwrap_or_else(|_| QueueStats {
                    active_tasks: 0,
                    pending_tasks: 0,
                    total_queued: 0,
                    queue_healthy: false,
                });
                Ok(ApiResponse::success(queue_stats))
            } else {
                Ok(ApiResponse::error(response.error.unwrap_or("Unknown error".to_string())))
            }
        }
        Err(e) => {
            log::error!("Failed to get queue stats: {}", e);
            Ok(ApiResponse::error(format!("Failed to get queue stats: {}", e)))
        }
    }
}

#[tauri::command]
pub async fn save_image(
    request: SaveImageRequest,
    python_manager: State<'_, PythonProcessManager>,
) -> Result<ApiResponse<SaveImageResponse>, String> {
    log::info!("Saving image: {}", request.filename);
    
    let request_data = serde_json::to_value(&request)
        .map_err(|e| format!("Failed to serialize request: {}", e))?;
    
    match python_manager.send_command("save_image", request_data).await {
        Ok(response) => {
            if response.success {
                let save_response: SaveImageResponse = serde_json::from_value(
                    response.data.unwrap_or(serde_json::Value::Null)
                ).unwrap_or_else(|_| SaveImageResponse {
                    success: false,
                    url: None,
                    message: Some("Failed to parse response".to_string()),
                    error: Some("Parse error".to_string()),
                });
                Ok(ApiResponse::success(save_response))
            } else {
                Ok(ApiResponse::error(response.error.unwrap_or("Unknown error".to_string())))
            }
        }
        Err(e) => {
            log::error!("Failed to save image: {}", e);
            Ok(ApiResponse::error(format!("Failed to save image: {}", e)))
        }
    }
}

