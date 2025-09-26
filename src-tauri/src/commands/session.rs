use serde::{Deserialize, Serialize};
use tauri::State;
use crate::python::process::PythonProcessManager;
use crate::commands::ApiResponse;

#[derive(Debug, Serialize, Deserialize)]
pub struct SessionRequest {
    pub session_id: Option<String>,
    pub user_data: Option<serde_json::Value>,
}

#[derive(Debug, Serialize, Deserialize)]
pub struct SessionResponse {
    pub success: bool,
    pub session_id: String,
    pub session_uuid: Option<String>,
    pub session_name: Option<String>,
    pub session_description: Option<String>,
    pub user_data: Option<serde_json::Value>,
    pub message: Option<String>,
    pub error: Option<String>,
}

#[derive(Debug, Serialize, Deserialize)]
pub struct PreferenceRequest {
    pub key: String,
    pub value: String,
}

#[derive(Debug, Serialize, Deserialize)]
pub struct PreferenceResponse {
    pub success: bool,
    pub preferences: Option<std::collections::HashMap<String, String>>,
    pub message: Option<String>,
    pub error: Option<String>,
}

#[derive(Debug, Serialize, Deserialize)]
pub struct HistoryResponse {
    pub success: bool,
    pub history: Option<Vec<GenerationHistoryRecord>>,
    pub count: Option<usize>,
    pub error: Option<String>,
}

#[derive(Debug, Serialize, Deserialize)]
pub struct GenerationHistoryRecord {
    pub id: Option<u32>,
    pub prompt: String,
    pub negative_prompt: Option<String>,
    pub width: u32,
    pub height: u32,
    pub num_inference_steps: u32,
    pub guidance_scale: f32,
    pub seed: Option<u32>,
    pub scheduler: String,
    pub model_name: Option<String>,
    pub lora_scale: Option<f32>,
    pub image_path: Option<String>,
    pub metadata: Option<serde_json::Value>,
    pub created_at: String,
}

#[tauri::command]
pub async fn create_session(
    user_data: Option<serde_json::Value>,
    python_manager: State<'_, PythonProcessManager>,
) -> Result<ApiResponse<SessionResponse>, String> {
    log::info!("Creating new session");
    
    let request_data = serde_json::json!({ "user_data": user_data });
    
    match python_manager.send_command("create_session", request_data).await {
        Ok(response) => {
            if response.success {
                let session_response: SessionResponse = serde_json::from_value(
                    response.data.unwrap_or(serde_json::Value::Null)
                ).unwrap_or_else(|_| SessionResponse {
                    success: false,
                    session_id: "error".to_string(),
                    session_uuid: None,
                    session_name: None,
                    session_description: None,
                    user_data: None,
                    message: Some("Failed to parse response".to_string()),
                    error: Some("Parse error".to_string()),
                });
                Ok(ApiResponse::success(session_response))
            } else {
                Ok(ApiResponse::error(response.error.unwrap_or("Unknown error".to_string())))
            }
        }
        Err(e) => {
            log::error!("Failed to create session: {}", e);
            Ok(ApiResponse::error(format!("Failed to create session: {}", e)))
        }
    }
}

#[tauri::command]
pub async fn get_session(
    session_id: String,
    python_manager: State<'_, PythonProcessManager>,
) -> Result<ApiResponse<SessionResponse>, String> {
    log::info!("Getting session: {}", session_id);
    
    let request_data = serde_json::json!({ "session_id": session_id });
    
    match python_manager.send_command("get_session", request_data).await {
        Ok(response) => {
            if response.success {
                let session_response: SessionResponse = serde_json::from_value(
                    response.data.unwrap_or(serde_json::Value::Null)
                ).unwrap_or_else(|_| SessionResponse {
                    success: false,
                    session_id: "error".to_string(),
                    session_uuid: None,
                    session_name: None,
                    session_description: None,
                    user_data: None,
                    message: Some("Failed to parse response".to_string()),
                    error: Some("Parse error".to_string()),
                });
                Ok(ApiResponse::success(session_response))
            } else {
                Ok(ApiResponse::error(response.error.unwrap_or("Unknown error".to_string())))
            }
        }
        Err(e) => {
            log::error!("Failed to get session: {}", e);
            Ok(ApiResponse::error(format!("Failed to get session: {}", e)))
        }
    }
}

#[tauri::command]
pub async fn update_session(
    session_id: String,
    user_data: serde_json::Value,
    python_manager: State<'_, PythonProcessManager>,
) -> Result<ApiResponse<SessionResponse>, String> {
    log::info!("Updating session: {}", session_id);
    
    let request_data = serde_json::json!({ 
        "session_id": session_id,
        "user_data": user_data 
    });
    
    match python_manager.send_command("update_session", request_data).await {
        Ok(response) => {
            if response.success {
                let session_response: SessionResponse = serde_json::from_value(
                    response.data.unwrap_or(serde_json::Value::Null)
                ).unwrap_or_else(|_| SessionResponse {
                    success: false,
                    session_id: "error".to_string(),
                    session_uuid: None,
                    session_name: None,
                    session_description: None,
                    user_data: None,
                    message: Some("Failed to parse response".to_string()),
                    error: Some("Parse error".to_string()),
                });
                Ok(ApiResponse::success(session_response))
            } else {
                Ok(ApiResponse::error(response.error.unwrap_or("Unknown error".to_string())))
            }
        }
        Err(e) => {
            log::error!("Failed to update session: {}", e);
            Ok(ApiResponse::error(format!("Failed to update session: {}", e)))
        }
    }
}

#[tauri::command]
pub async fn delete_session(
    session_id: String,
    python_manager: State<'_, PythonProcessManager>,
) -> Result<ApiResponse<SessionResponse>, String> {
    log::info!("Deleting session: {}", session_id);
    
    let request_data = serde_json::json!({ "session_id": session_id });
    
    match python_manager.send_command("delete_session", request_data).await {
        Ok(response) => {
            if response.success {
                let session_response: SessionResponse = serde_json::from_value(
                    response.data.unwrap_or(serde_json::Value::Null)
                ).unwrap_or_else(|_| SessionResponse {
                    success: false,
                    session_id: "error".to_string(),
                    session_uuid: None,
                    session_name: None,
                    session_description: None,
                    user_data: None,
                    message: Some("Failed to parse response".to_string()),
                    error: Some("Parse error".to_string()),
                });
                Ok(ApiResponse::success(session_response))
            } else {
                Ok(ApiResponse::error(response.error.unwrap_or("Unknown error".to_string())))
            }
        }
        Err(e) => {
            log::error!("Failed to delete session: {}", e);
            Ok(ApiResponse::error(format!("Failed to delete session: {}", e)))
        }
    }
}

#[tauri::command]
pub async fn get_session_history(
    session_id: String,
    limit: Option<u32>,
    python_manager: State<'_, PythonProcessManager>,
) -> Result<ApiResponse<HistoryResponse>, String> {
    log::info!("Getting session history for: {}", session_id);
    
    let request_data = serde_json::json!({ 
        "session_id": session_id,
        "limit": limit.unwrap_or(50)
    });
    
    match python_manager.send_command("get_session_history", request_data).await {
        Ok(response) => {
            if response.success {
                let history_response: HistoryResponse = serde_json::from_value(
                    response.data.unwrap_or(serde_json::Value::Null)
                ).unwrap_or_else(|_| HistoryResponse {
                    success: false,
                    history: None,
                    count: None,
                    error: Some("Failed to parse response".to_string()),
                });
                Ok(ApiResponse::success(history_response))
            } else {
                Ok(ApiResponse::error(response.error.unwrap_or("Unknown error".to_string())))
            }
        }
        Err(e) => {
            log::error!("Failed to get session history: {}", e);
            Ok(ApiResponse::error(format!("Failed to get session history: {}", e)))
        }
    }
}

#[tauri::command]
pub async fn set_preference(
    session_id: String,
    request: PreferenceRequest,
    python_manager: State<'_, PythonProcessManager>,
) -> Result<ApiResponse<PreferenceResponse>, String> {
    log::info!("Setting preference for session: {}", session_id);
    
    let request_data = serde_json::json!({ 
        "session_id": session_id,
        "key": request.key,
        "value": request.value
    });
    
    match python_manager.send_command("set_preference", request_data).await {
        Ok(response) => {
            if response.success {
                let preference_response: PreferenceResponse = serde_json::from_value(
                    response.data.unwrap_or(serde_json::Value::Null)
                ).unwrap_or_else(|_| PreferenceResponse {
                    success: false,
                    preferences: None,
                    message: Some("Failed to parse response".to_string()),
                    error: Some("Parse error".to_string()),
                });
                Ok(ApiResponse::success(preference_response))
            } else {
                Ok(ApiResponse::error(response.error.unwrap_or("Unknown error".to_string())))
            }
        }
        Err(e) => {
            log::error!("Failed to set preference: {}", e);
            Ok(ApiResponse::error(format!("Failed to set preference: {}", e)))
        }
    }
}

#[tauri::command]
pub async fn get_preferences(
    session_id: String,
    python_manager: State<'_, PythonProcessManager>,
) -> Result<ApiResponse<PreferenceResponse>, String> {
    log::info!("Getting preferences for session: {}", session_id);
    
    let request_data = serde_json::json!({ "session_id": session_id });
    
    match python_manager.send_command("get_preferences", request_data).await {
        Ok(response) => {
            if response.success {
                let preference_response: PreferenceResponse = serde_json::from_value(
                    response.data.unwrap_or(serde_json::Value::Null)
                ).unwrap_or_else(|_| PreferenceResponse {
                    success: false,
                    preferences: None,
                    message: Some("Failed to parse response".to_string()),
                    error: Some("Parse error".to_string()),
                });
                Ok(ApiResponse::success(preference_response))
            } else {
                Ok(ApiResponse::error(response.error.unwrap_or("Unknown error".to_string())))
            }
        }
        Err(e) => {
            log::error!("Failed to get preferences: {}", e);
            Ok(ApiResponse::error(format!("Failed to get preferences: {}", e)))
        }
    }
}

#[tauri::command]
pub async fn get_preference(
    session_id: String,
    key: String,
    python_manager: State<'_, PythonProcessManager>,
) -> Result<ApiResponse<PreferenceResponse>, String> {
    log::info!("Getting preference for session: {} key: {}", session_id, key);
    
    let request_data = serde_json::json!({ 
        "session_id": session_id,
        "key": key
    });
    
    match python_manager.send_command("get_preference", request_data).await {
        Ok(response) => {
            if response.success {
                let preference_response: PreferenceResponse = serde_json::from_value(
                    response.data.unwrap_or(serde_json::Value::Null)
                ).unwrap_or_else(|_| PreferenceResponse {
                    success: false,
                    preferences: None,
                    message: Some("Failed to parse response".to_string()),
                    error: Some("Parse error".to_string()),
                });
                Ok(ApiResponse::success(preference_response))
            } else {
                Ok(ApiResponse::error(response.error.unwrap_or("Unknown error".to_string())))
            }
        }
        Err(e) => {
            log::error!("Failed to get preference: {}", e);
            Ok(ApiResponse::error(format!("Failed to get preference: {}", e)))
        }
    }
}
