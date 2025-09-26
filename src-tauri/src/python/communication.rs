use serde::{Deserialize, Serialize};
use serde_json::Value;

#[derive(Debug, Serialize, Deserialize)]
pub struct PythonCommand {
    pub command_type: String,
    pub data: Value,
}

#[derive(Debug, Serialize, Deserialize)]
pub struct PythonResponse {
    pub success: bool,
    pub data: Option<Value>,
    pub error: Option<String>,
}

impl PythonResponse {
    pub fn success(data: Value) -> Self {
        Self {
            success: true,
            data: Some(data),
            error: None,
        }
    }

    pub fn error(error: String) -> Self {
        Self {
            success: false,
            data: None,
            error: Some(error),
        }
    }
}

// Command types for communication with Python
pub const CMD_GET_MODELS: &str = "get_models";
pub const CMD_GET_MODEL_INFO: &str = "get_model_info";
pub const CMD_SWITCH_MODEL: &str = "switch_model";
pub const CMD_LOAD_MODEL: &str = "load_model";
pub const CMD_GET_LORA_MODELS: &str = "get_lora_models";
pub const CMD_GENERATE_IMAGE: &str = "generate_image";
pub const CMD_SUBMIT_GENERATION_TASK: &str = "submit_generation_task";
pub const CMD_GET_TASK_STATUS: &str = "get_task_status";
pub const CMD_GET_QUEUE_STATS: &str = "get_queue_stats";
pub const CMD_SAVE_IMAGE: &str = "save_image";
pub const CMD_GET_GALLERY_IMAGES: &str = "get_gallery_images";
pub const CMD_CREATE_SESSION: &str = "create_session";
pub const CMD_GET_SESSION: &str = "get_session";
pub const CMD_UPDATE_SESSION: &str = "update_session";
pub const CMD_DELETE_SESSION: &str = "delete_session";
pub const CMD_GET_SESSION_HISTORY: &str = "get_session_history";
pub const CMD_SET_PREFERENCE: &str = "set_preference";
pub const CMD_GET_PREFERENCES: &str = "get_preferences";
pub const CMD_GET_PREFERENCE: &str = "get_preference";
pub const CMD_GET_HEALTH: &str = "get_health";
pub const CMD_GET_SYSTEM_STATUS: &str = "get_system_status";
pub const CMD_GET_AUTH_STATUS: &str = "get_auth_status";
pub const CMD_CLEANUP_RESOURCES: &str = "cleanup_resources";
pub const CMD_UPLOAD_MODEL: &str = "upload_model";
pub const CMD_DELETE_MODEL: &str = "delete_model";
pub const CMD_GET_IMAGE_METADATA: &str = "get_image_metadata";
pub const CMD_DELETE_IMAGE: &str = "delete_image";
pub const CMD_HEALTH_CHECK: &str = "health_check";
