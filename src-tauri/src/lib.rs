mod commands;
mod python;
mod utils;

use commands::*;
use python::*;
use utils::*;
use std::sync::Arc;
use tokio::sync::Mutex;

#[cfg_attr(mobile, tauri::mobile_entry_point)]
pub fn run() {
  tauri::Builder::default()
    .setup(|app| {
      if cfg!(debug_assertions) {
        app.handle().plugin(
          tauri_plugin_log::Builder::default()
            .level(log::LevelFilter::Info)
            .build(),
        )?;
      }
      Ok(())
    })
    .manage(Arc::new(Mutex::new(PythonProcessManager::new(config::AppConfig::load()))))
    .invoke_handler(tauri::generate_handler![
      // System commands
      system::health_check,
      system::get_system_status,
      system::cleanup_resources,
      
      // Model commands
      models::get_models,
      models::get_model_info,
      models::switch_model,
      models::load_model,
      models::get_lora_models,
      models::upload_model,
      models::delete_model,
      
      // Generation commands
      generation::generate_image,
      generation::submit_generation_task,
      generation::get_task_status,
      generation::get_queue_stats,
      generation::save_image,
      
      // Session commands
      session::create_session,
      session::get_session,
      session::update_session,
      session::delete_session,
      session::get_session_history,
      session::set_preference,
      session::get_preferences,
      session::get_preference,
      
      // Gallery commands
      gallery::get_gallery_images,
      gallery::get_image_metadata,
      gallery::delete_image,
    ])
    .run(tauri::generate_context!())
    .expect("error while running tauri application");
}
