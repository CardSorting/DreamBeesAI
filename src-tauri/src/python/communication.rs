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


