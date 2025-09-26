use serde::{Deserialize, Serialize};
use std::path::PathBuf;

#[derive(Debug, Serialize, Deserialize, Clone)]
pub struct AppConfig {
    pub python_backend_path: PathBuf,
    pub python_executable: String,
    pub backend_port: u16,
    pub backend_host: String,
    pub models_path: PathBuf,
    pub output_path: PathBuf,
    pub database_path: PathBuf,
    pub log_level: String,
    pub max_concurrent_tasks: usize,
    pub task_timeout_seconds: u64,
}

impl Default for AppConfig {
    fn default() -> Self {
        Self {
            python_backend_path: PathBuf::from("../backend/src"),
            python_executable: "python3".to_string(),
            backend_port: 8000,
            backend_host: "127.0.0.1".to_string(),
            models_path: PathBuf::from("../backend/model"),
            output_path: PathBuf::from("../frontend/public/generated"),
            database_path: PathBuf::from("../backend/database.db"),
            log_level: "info".to_string(),
            max_concurrent_tasks: 4,
            task_timeout_seconds: 300,
        }
    }
}

impl AppConfig {
    pub fn load() -> Self {
        // For now, return default config
        // In the future, this could load from a config file
        Self::default()
    }

    pub fn get_backend_url(&self) -> String {
        format!("http://{}:{}", self.backend_host, self.backend_port)
    }

    pub fn get_health_check_url(&self) -> String {
        format!("{}/health", self.get_backend_url())
    }
}
