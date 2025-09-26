use serde::{Deserialize, Serialize};

#[derive(Debug, Serialize, Deserialize)]
pub struct AppError {
    pub message: String,
    pub error_type: ErrorType,
}

#[derive(Debug, Serialize, Deserialize)]
pub enum ErrorType {
    PythonProcessError,
    PythonCommunicationError,
    ModelError,
    GenerationError,
    SessionError,
    FileSystemError,
    ConfigurationError,
    NetworkError,
    ValidationError,
    InternalError,
}

impl AppError {
    pub fn new(message: String, error_type: ErrorType) -> Self {
        Self { message, error_type }
    }

    pub fn python_process_error(message: String) -> Self {
        Self::new(message, ErrorType::PythonProcessError)
    }

    pub fn python_communication_error(message: String) -> Self {
        Self::new(message, ErrorType::PythonCommunicationError)
    }

    pub fn model_error(message: String) -> Self {
        Self::new(message, ErrorType::ModelError)
    }

    pub fn generation_error(message: String) -> Self {
        Self::new(message, ErrorType::GenerationError)
    }

    pub fn session_error(message: String) -> Self {
        Self::new(message, ErrorType::SessionError)
    }

    pub fn file_system_error(message: String) -> Self {
        Self::new(message, ErrorType::FileSystemError)
    }

    pub fn configuration_error(message: String) -> Self {
        Self::new(message, ErrorType::ConfigurationError)
    }

    pub fn network_error(message: String) -> Self {
        Self::new(message, ErrorType::NetworkError)
    }

    pub fn validation_error(message: String) -> Self {
        Self::new(message, ErrorType::ValidationError)
    }

    pub fn internal_error(message: String) -> Self {
        Self::new(message, ErrorType::InternalError)
    }
}

impl std::fmt::Display for AppError {
    fn fmt(&self, f: &mut std::fmt::Formatter<'_>) -> std::fmt::Result {
        write!(f, "{}: {}", format!("{:?}", self.error_type), self.message)
    }
}

impl std::error::Error for AppError {}

pub type AppResult<T> = Result<T, AppError>;
