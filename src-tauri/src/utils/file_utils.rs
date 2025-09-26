use crate::utils::error::{AppError, AppResult};
use std::path::{Path, PathBuf};

pub fn ensure_directory_exists(path: &Path) -> AppResult<()> {
    if !path.exists() {
        std::fs::create_dir_all(path)
            .map_err(|e| AppError::file_system_error(format!("Failed to create directory {:?}: {}", path, e)))?;
    }
    Ok(())
}

pub fn get_file_extension(path: &Path) -> Option<String> {
    path.extension()
        .and_then(|ext| ext.to_str())
        .map(|s| s.to_lowercase())
}

pub fn is_image_file(path: &Path) -> bool {
    if let Some(ext) = get_file_extension(path) {
        matches!(ext.as_str(), "jpg" | "jpeg" | "png" | "gif" | "bmp" | "webp")
    } else {
        false
    }
}

pub fn is_model_file(path: &Path) -> bool {
    if let Some(ext) = get_file_extension(path) {
        matches!(ext.as_str(), "safetensors" | "ckpt" | "pt" | "pth")
    } else {
        false
    }
}

pub fn get_relative_path(base: &Path, target: &Path) -> AppResult<PathBuf> {
    target.strip_prefix(base)
        .map(|p| p.to_path_buf())
        .map_err(|e| AppError::file_system_error(format!("Failed to get relative path: {}", e)))
}

pub fn sanitize_filename(filename: &str) -> String {
    filename
        .chars()
        .map(|c| if c.is_alphanumeric() || c == '.' || c == '-' || c == '_' { c } else { '_' })
        .collect()
}

pub fn get_file_size(path: &Path) -> AppResult<u64> {
    std::fs::metadata(path)
        .map(|metadata| metadata.len())
        .map_err(|e| AppError::file_system_error(format!("Failed to get file size for {:?}: {}", path, e)))
}

pub fn copy_file(src: &Path, dst: &Path) -> AppResult<()> {
    // Ensure destination directory exists
    if let Some(parent) = dst.parent() {
        ensure_directory_exists(parent)?;
    }
    
    std::fs::copy(src, dst)
        .map(|_| ())
        .map_err(|e| AppError::file_system_error(format!("Failed to copy file from {:?} to {:?}: {}", src, dst, e)))
}

pub fn move_file(src: &Path, dst: &Path) -> AppResult<()> {
    // Ensure destination directory exists
    if let Some(parent) = dst.parent() {
        ensure_directory_exists(parent)?;
    }
    
    std::fs::rename(src, dst)
        .map_err(|e| AppError::file_system_error(format!("Failed to move file from {:?} to {:?}: {}", src, dst, e)))
}

pub fn delete_file(path: &Path) -> AppResult<()> {
    std::fs::remove_file(path)
        .map_err(|e| AppError::file_system_error(format!("Failed to delete file {:?}: {}", path, e)))
}

pub fn list_files_in_directory(dir: &Path, recursive: bool) -> AppResult<Vec<PathBuf>> {
    if !dir.exists() {
        return Ok(vec![]);
    }

    let mut files = Vec::new();
    
    if recursive {
        for entry in walkdir::WalkDir::new(dir) {
            let entry = entry.map_err(|e| AppError::file_system_error(format!("Failed to read directory entry: {}", e)))?;
            if entry.file_type().is_file() {
                files.push(entry.path().to_path_buf());
            }
        }
    } else {
        for entry in std::fs::read_dir(dir)
            .map_err(|e| AppError::file_system_error(format!("Failed to read directory {:?}: {}", dir, e)))?
        {
            let entry = entry.map_err(|e| AppError::file_system_error(format!("Failed to read directory entry: {}", e)))?;
            if entry.file_type().map_err(|e| AppError::file_system_error(format!("Failed to get file type: {}", e)))?.is_file() {
                files.push(entry.path());
            }
        }
    }
    
    Ok(files)
}
