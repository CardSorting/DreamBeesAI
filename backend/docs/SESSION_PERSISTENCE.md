# Session Persistence Implementation

This document describes the implementation of session persistence using Drizzle ORM and SQLite for the DreamBeesArt application.

## Overview

The session persistence system provides:
- **User Session Management**: Create, validate, update, and delete user sessions
- **Generation History**: Track all image generation requests and results
- **User Preferences**: Store and retrieve user settings and preferences
- **Automatic Cleanup**: Remove expired sessions and old data

## Architecture

### Backend Components

#### 1. Database Layer (`database.py`)
- **Drizzle ORM Integration**: Uses Drizzle ORM with SQLite for type-safe database operations
- **Schema Definition**: Defines tables for sessions, generation history, and user preferences
- **Connection Management**: Handles database initialization and cleanup
- **Raw SQL Operations**: Uses aiosqlite for direct SQL operations for better control

#### 2. Session Manager (`session_manager.py`)
- **Session Lifecycle**: Manages session creation, validation, and cleanup
- **Preference Management**: Handles user preference storage and retrieval
- **History Tracking**: Saves and retrieves generation history
- **Background Tasks**: Integrates with FastAPI background tasks

#### 3. FastAPI Integration (`fastapi_backend.py`)
- **Session Endpoints**: RESTful API for session management
- **Dependency Injection**: Session validation as FastAPI dependency
- **Background Processing**: Automatic history saving and preference updates
- **Error Handling**: Comprehensive error handling and logging

### Frontend Components

#### 1. Session Service (`services/session.ts`)
- **Session Management**: Handles session creation and validation
- **Preference Storage**: Manages user preferences with localStorage fallback
- **History Integration**: Loads and displays generation history
- **Offline Support**: Caches preferences locally for offline access

#### 2. API Service Updates (`services/api.ts`)
- **Session Endpoints**: New API methods for session management
- **Type Definitions**: TypeScript interfaces for session data
- **Error Handling**: Improved error handling for session operations

#### 3. UI Integration
- **App Initialization**: Session manager initialization on app startup
- **Generate Page**: Automatic preference saving and history tracking
- **Gallery Page**: History tab showing generation records

## Database Schema

### Tables

#### `user_sessions`
```sql
CREATE TABLE user_sessions (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    session_id TEXT NOT NULL UNIQUE,
    user_data TEXT,
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL,
    expires_at TEXT NOT NULL,
    is_active INTEGER NOT NULL DEFAULT 1
);
```

#### `generation_history`
```sql
CREATE TABLE generation_history (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    session_id TEXT NOT NULL,
    prompt TEXT NOT NULL,
    negative_prompt TEXT,
    width INTEGER NOT NULL,
    height INTEGER NOT NULL,
    num_inference_steps INTEGER NOT NULL,
    guidance_scale REAL NOT NULL,
    seed INTEGER,
    scheduler TEXT NOT NULL,
    model_name TEXT,
    lora_scale REAL,
    image_path TEXT,
    metadata TEXT,
    created_at TEXT NOT NULL
);
```

#### `user_preferences`
```sql
CREATE TABLE user_preferences (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    session_id TEXT NOT NULL,
    preference_key TEXT NOT NULL,
    preference_value TEXT NOT NULL,
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL
);
```

### Indexes
- `idx_sessions_session_id` on `user_sessions(session_id)`
- `idx_sessions_expires_at` on `user_sessions(expires_at)`
- `idx_generation_session_id` on `generation_history(session_id)`
- `idx_generation_created_at` on `generation_history(created_at)`
- `idx_preferences_session_id` on `user_preferences(session_id)`
- `idx_preferences_key` on `user_preferences(preference_key)`

## API Endpoints

### Session Management
- `POST /session/create` - Create a new session
- `GET /session/{session_id}` - Get session information
- `PUT /session/{session_id}` - Update session data
- `DELETE /session/{session_id}` - Delete a session

### Generation History
- `GET /session/{session_id}/history` - Get generation history

### User Preferences
- `POST /session/{session_id}/preferences` - Set a preference
- `GET /session/{session_id}/preferences` - Get all preferences
- `GET /session/{session_id}/preferences/{key}` - Get specific preference

## Configuration

### Default Preferences
```typescript
const DEFAULT_PREFERENCES = {
  defaultWidth: 512,
  defaultHeight: 512,
  defaultSteps: 20,
  defaultCfg: 7.0,
  defaultScheduler: 'DPM++ 2M',
  defaultLoraScale: 1.0,
  uiTheme: 'dark',
  autoSaveImages: true,
  showMetadata: true,
  galleryView: 'grid'
}
```

### Session Settings
- **Session Timeout**: 24 hours (configurable)
- **Database Location**: `dreambeesart.db` in project root
- **Auto-cleanup**: Expired sessions cleaned on startup

## Usage Examples

### Backend Usage

```python
# Create a session
session_id = await session_manager.create_new_session({"user_id": "123"})

# Validate session
session = await session_manager.validate_session(session_id)

# Set preference
await session_manager.set_preference(session_id, "default_width", "1024")

# Save generation record
await session_manager.save_generation(session_id, {
    "prompt": "a beautiful landscape",
    "width": 1024,
    "height": 1024
})

# Get history
history = await session_manager.get_session_history(session_id)
```

### Frontend Usage

```typescript
// Initialize session manager
await sessionManager.initialize()

// Get current session
const sessionId = sessionManager.getSessionId()

// Set preference
await sessionManager.setPreference('defaultWidth', 1024)

// Get preferences
const preferences = sessionManager.getPreferences()

// Refresh history
await sessionManager.refreshHistory()
```

## Features

### Automatic Features
- **Session Auto-creation**: New sessions created automatically
- **Preference Persistence**: Form data saved as preferences
- **History Tracking**: All generations automatically recorded
- **Auto-save Images**: Images saved based on user preference
- **Session Cleanup**: Expired sessions automatically removed

### User Experience
- **Seamless Persistence**: No user intervention required
- **Offline Support**: Preferences cached locally
- **History View**: Complete generation history in gallery
- **Preference Management**: Settings persist across sessions

## Testing

Run the test script to verify functionality:

```bash
python test_session_db.py
```

This will test:
- Database initialization
- Session creation and validation
- Preference management
- Generation history
- Session cleanup

## Dependencies

### Backend
- `drizzle-orm>=0.29.0` - Type-safe ORM
- `aiosqlite>=0.19.0` - Async SQLite driver

### Frontend
- No additional dependencies (uses existing React/TypeScript setup)

## Security Considerations

- **Session Validation**: All session operations validate session existence
- **Data Sanitization**: User input sanitized before database storage
- **Expiration Handling**: Sessions automatically expire and are cleaned up
- **Error Handling**: Comprehensive error handling prevents data corruption

## Performance

- **Indexed Queries**: Database indexes for fast lookups
- **Background Processing**: Non-blocking operations for better UX
- **Efficient Storage**: JSON storage for complex data structures
- **Connection Pooling**: Efficient database connection management

## Future Enhancements

- **User Authentication**: Integration with user accounts
- **Data Export**: Export session data and history
- **Analytics**: Usage statistics and insights
- **Backup/Restore**: Session data backup functionality
- **Multi-device Sync**: Cross-device session synchronization
