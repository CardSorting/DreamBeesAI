use tauri::State;
use serde::{Deserialize, Serialize};
use crate::commands::ApiResponse;
use crate::python::process::PythonProcessManager;

#[derive(Debug, Serialize, Deserialize)]
pub struct GalleryImage {
    pub id: String,
    pub filename: String,
    pub path: String,
    pub size: u64,
    pub created_at: String,
    pub metadata: Option<serde_json::Value>,
}

#[derive(Debug, Serialize, Deserialize)]
pub struct ImageMetadata {
    pub id: String,
    pub filename: String,
    pub path: String,
    pub size: u64,
    pub created_at: String,
    pub prompt: Option<String>,
    pub negative_prompt: Option<String>,
    pub model_name: Option<String>,
    pub lora_models: Option<Vec<String>>,
    pub steps: Option<i32>,
    pub guidance_scale: Option<f32>,
    pub seed: Option<i64>,
    pub width: Option<i32>,
    pub height: Option<i32>,
    pub sampler: Option<String>,
    pub scheduler: Option<String>,
}

#[tauri::command]
pub async fn get_gallery_images(
    python_manager: State<'_, PythonProcessManager>,
) -> Result<ApiResponse<Vec<GalleryImage>>, String> {
    match python_manager.send_command("get_gallery_images", serde_json::Value::Null).await {
        Ok(response) => {
            if response.success {
                let images: Vec<GalleryImage> = serde_json::from_value(
                    response.data.unwrap_or(serde_json::Value::Array(vec![]))
                ).unwrap_or_default();
                Ok(ApiResponse::success(images))
            } else {
                Ok(ApiResponse::error(response.error.unwrap_or("Unknown error".to_string())))
            }
        }
        Err(e) => Ok(ApiResponse::error(e.to_string()))
    }
}

#[tauri::command]
pub async fn get_image_metadata(
    python_manager: State<'_, PythonProcessManager>,
    image_id: String,
) -> Result<ApiResponse<ImageMetadata>, String> {
    let data = serde_json::json!({
        "image_id": image_id
    });

    match python_manager.send_command("get_image_metadata", data).await {
        Ok(response) => {
            if response.success {
                let metadata: ImageMetadata = serde_json::from_value(
                    response.data.unwrap_or(serde_json::Value::Null)
                ).unwrap_or_else(|_| ImageMetadata {
                    id: image_id,
                    filename: "".to_string(),
                    path: "".to_string(),
                    size: 0,
                    created_at: "".to_string(),
                    prompt: None,
                    negative_prompt: None,
                    model_name: None,
                    lora_models: None,
                    steps: None,
                    guidance_scale: None,
                    seed: None,
                    width: None,
                    height: None,
                    sampler: None,
                    scheduler: None,
                });
                Ok(ApiResponse::success(metadata))
            } else {
                Ok(ApiResponse::error(response.error.unwrap_or("Unknown error".to_string())))
            }
        }
        Err(e) => Ok(ApiResponse::error(e.to_string()))
    }
}

#[tauri::command]
pub async fn delete_image(
    python_manager: State<'_, PythonProcessManager>,
    image_id: String,
) -> Result<ApiResponse<bool>, String> {
    let data = serde_json::json!({
        "image_id": image_id
    });

    match python_manager.send_command("delete_image", data).await {
        Ok(response) => {
            if response.success {
                Ok(ApiResponse::success(true))
            } else {
                Ok(ApiResponse::error(response.error.unwrap_or("Unknown error".to_string())))
            }
        }
        Err(e) => Ok(ApiResponse::error(e.to_string()))
    }
}
