/**
 * Session Management Service
 * =========================
 * 
 * This service handles session persistence and user preferences
 * for the DreamBeesArt frontend application.
 */

import DreamBeesArtAPIAdapter from './api-adapter'

export interface SessionData {
  sessionId: string
  sessionUuid: string
  sessionName?: string
  sessionDescription?: string
  userData?: Record<string, any>
  preferences: Record<string, string>
  history: Array<{
    id?: number
    prompt: string
    negative_prompt?: string
    width: number
    height: number
    num_inference_steps: number
    guidance_scale: number
    seed?: number
    scheduler: string
    model_name?: string
    lora_scale?: number
    image_path?: string
    metadata?: Record<string, any>
    created_at: string
  }>
}

export interface UserPreferences {
  defaultModel?: string
  defaultWidth: number
  defaultHeight: number
  defaultSteps: number
  defaultCfg: number
  defaultScheduler: string
  defaultLoraScale: number
  uiTheme: 'light' | 'dark'
  autoSaveImages: boolean
  showMetadata: boolean
  galleryView: 'grid' | 'list'
}

class SessionManager {
  private sessionId: string | null = null
  private sessionData: SessionData | null = null
  private preferences: UserPreferences | null = null
  private isInitialized = false

  // Session storage keys
  private readonly SESSION_ID_KEY = 'dreambeesart_session_id'
  private readonly PREFERENCES_KEY = 'dreambeesart_preferences'

  // Default preferences
  private readonly DEFAULT_PREFERENCES: UserPreferences = {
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

  /**
   * Initialize the session manager
   */
  async initialize(): Promise<void> {
    if (this.isInitialized) return

    try {
      // Try to restore session from localStorage
      const storedSessionId = localStorage.getItem(this.SESSION_ID_KEY)
      
        if (storedSessionId) {
        // Validate existing session
        const sessionResponse = await DreamBeesArtAPIAdapter.getSession(storedSessionId)
        if (sessionResponse.success) {
          this.sessionId = storedSessionId
          this.sessionData = {
            sessionId: storedSessionId,
            sessionUuid: sessionResponse.session_uuid || storedSessionId,
            sessionName: sessionResponse.session_name,
            sessionDescription: sessionResponse.session_description,
            userData: sessionResponse.user_data,
            preferences: {},
            history: []
          }
          
          // Load preferences and history
          await this.loadPreferences()
          await this.loadHistory()
          
          console.log('✅ Restored existing session:', storedSessionId)
        } else {
          // Session is invalid, create new one
          await this.createNewSession()
        }
      } else {
        // No existing session, create new one
        await this.createNewSession()
      }

      this.isInitialized = true
      console.log('✅ Session manager initialized')
      
    } catch (error) {
      console.error('❌ Failed to initialize session manager:', error)
      // Fallback: create new session
      await this.createNewSession()
      this.isInitialized = true
    }
  }

  /**
   * Create a new session
   */
  private async createNewSession(): Promise<void> {
    try {
      const response = await DreamBeesArtAPIAdapter.createSession()
      if (response.success) {
        this.sessionId = response.session_id
        this.sessionData = {
          sessionId: response.session_id,
          sessionUuid: response.session_uuid || response.session_id,
          sessionName: response.session_name,
          sessionDescription: response.session_description,
          userData: response.user_data,
          preferences: {},
          history: []
        }
        
        // Store session ID in localStorage
        localStorage.setItem(this.SESSION_ID_KEY, response.session_id)
        
        // Initialize default preferences
        await this.initializeDefaultPreferences()
        await this.loadPreferences()
        
        console.log('✅ Created new session:', response.session_id)
      } else {
        throw new Error(response.error || 'Failed to create session')
      }
    } catch (error) {
      console.error('❌ Failed to create new session:', error)
      throw error
    }
  }

  /**
   * Initialize default preferences
   */
  private async initializeDefaultPreferences(): Promise<void> {
    if (!this.sessionId) return

    try {
      const preferenceMap = {
        'default_width': this.DEFAULT_PREFERENCES.defaultWidth.toString(),
        'default_height': this.DEFAULT_PREFERENCES.defaultHeight.toString(),
        'default_steps': this.DEFAULT_PREFERENCES.defaultSteps.toString(),
        'default_cfg': this.DEFAULT_PREFERENCES.defaultCfg.toString(),
        'default_scheduler': this.DEFAULT_PREFERENCES.defaultScheduler,
        'default_lora_scale': this.DEFAULT_PREFERENCES.defaultLoraScale.toString(),
        'ui_theme': this.DEFAULT_PREFERENCES.uiTheme,
        'auto_save_images': this.DEFAULT_PREFERENCES.autoSaveImages.toString(),
        'show_metadata': this.DEFAULT_PREFERENCES.showMetadata.toString(),
        'gallery_view': this.DEFAULT_PREFERENCES.galleryView
      }

      for (const [key, value] of Object.entries(preferenceMap)) {
        await DreamBeesArtAPIAdapter.setPreference(this.sessionId, key, value)
      }

      console.log('✅ Initialized default preferences')
    } catch (error) {
      console.error('❌ Failed to initialize default preferences:', error)
    }
  }

  /**
   * Load user preferences
   */
  private async loadPreferences(): Promise<void> {
    if (!this.sessionId) return

    try {
      const response = await DreamBeesArtAPIAdapter.getPreferences(this.sessionId)
      if (response.success && response.preferences) {
        this.preferences = this.parsePreferences(response.preferences)
        
        // Store in localStorage for offline access
        localStorage.setItem(this.PREFERENCES_KEY, JSON.stringify(this.preferences))
        
        console.log('✅ Loaded user preferences')
      }
    } catch (error) {
      console.error('❌ Failed to load preferences:', error)
      // Fallback to default preferences
      this.preferences = { ...this.DEFAULT_PREFERENCES }
    }
  }

  /**
   * Load session history
   */
  private async loadHistory(): Promise<void> {
    if (!this.sessionId || !this.sessionData) return

    try {
      const response = await DreamBeesArtAPIAdapter.getSessionHistory(this.sessionId, 50)
      if (response.success && response.history) {
        this.sessionData.history = response.history
        console.log(`✅ Loaded ${response.history.length} history records`)
      }
    } catch (error) {
      console.error('❌ Failed to load session history:', error)
    }
  }

  /**
   * Parse preferences from string values
   */
  private parsePreferences(prefs: Record<string, string>): UserPreferences {
    return {
      defaultModel: prefs.default_model,
      defaultWidth: parseInt(prefs.default_width) || this.DEFAULT_PREFERENCES.defaultWidth,
      defaultHeight: parseInt(prefs.default_height) || this.DEFAULT_PREFERENCES.defaultHeight,
      defaultSteps: parseInt(prefs.default_steps) || this.DEFAULT_PREFERENCES.defaultSteps,
      defaultCfg: parseFloat(prefs.default_cfg) || this.DEFAULT_PREFERENCES.defaultCfg,
      defaultScheduler: prefs.default_scheduler || this.DEFAULT_PREFERENCES.defaultScheduler,
      defaultLoraScale: parseFloat(prefs.default_lora_scale) || this.DEFAULT_PREFERENCES.defaultLoraScale,
      uiTheme: (prefs.ui_theme as 'light' | 'dark') || this.DEFAULT_PREFERENCES.uiTheme,
      autoSaveImages: prefs.auto_save_images === 'true',
      showMetadata: prefs.show_metadata === 'true',
      galleryView: (prefs.gallery_view as 'grid' | 'list') || this.DEFAULT_PREFERENCES.galleryView
    }
  }

  /**
   * Get current session ID
   */
  getSessionId(): string | null {
    return this.sessionId
  }

  /**
   * Get current session data
   */
  getSessionData(): SessionData | null {
    return this.sessionData
  }

  /**
   * Get user preferences
   */
  getPreferences(): UserPreferences | null {
    return this.preferences
  }

  /**
   * Set a user preference
   */
  async setPreference(key: keyof UserPreferences, value: any): Promise<boolean> {
    if (!this.sessionId || !this.preferences) return false

    try {
      // Update local preferences
      (this.preferences as any)[key] = value

      // Map to backend preference keys
      const backendKeyMap: Record<keyof UserPreferences, string> = {
        defaultModel: 'default_model',
        defaultWidth: 'default_width',
        defaultHeight: 'default_height',
        defaultSteps: 'default_steps',
        defaultCfg: 'default_cfg',
        defaultScheduler: 'default_scheduler',
        defaultLoraScale: 'default_lora_scale',
        uiTheme: 'ui_theme',
        autoSaveImages: 'auto_save_images',
        showMetadata: 'show_metadata',
        galleryView: 'gallery_view'
      }

      const backendKey = backendKeyMap[key]
      const backendValue = value.toString()

      // Update on backend
      const response = await DreamBeesArtAPIAdapter.setPreference(this.sessionId, backendKey, backendValue)
      
      if (response.success) {
        // Update localStorage
        localStorage.setItem(this.PREFERENCES_KEY, JSON.stringify(this.preferences))
        console.log(`✅ Updated preference ${key}:`, value)
        return true
      } else {
        console.error('❌ Failed to update preference:', response.error)
        return false
      }
    } catch (error) {
      console.error('❌ Failed to set preference:', error)
      return false
    }
  }

  /**
   * Get a specific preference value
   */
  getPreference<K extends keyof UserPreferences>(key: K): UserPreferences[K] | undefined {
    return this.preferences?.[key]
  }

  /**
   * Update session user data
   */
  async updateUserData(userData: Record<string, any>): Promise<boolean> {
    if (!this.sessionId || !this.sessionData) return false

    try {
      const response = await DreamBeesArtAPIAdapter.updateSession(this.sessionId, userData)
      if (response.success) {
        this.sessionData.userData = userData
        console.log('✅ Updated session user data')
        return true
      } else {
        console.error('❌ Failed to update user data:', response.error)
        return false
      }
    } catch (error) {
      console.error('❌ Failed to update user data:', error)
      return false
    }
  }

  /**
   * Refresh session history
   */
  async refreshHistory(): Promise<void> {
    await this.loadHistory()
  }

  /**
   * Clear session (logout)
   */
  async clearSession(): Promise<void> {
    if (this.sessionId) {
      try {
        await DreamBeesArtAPIAdapter.deleteSession(this.sessionId)
      } catch (error) {
        console.error('❌ Failed to delete session on server:', error)
      }
    }

    // Clear local data
    this.sessionId = null
    this.sessionData = null
    this.preferences = null
    this.isInitialized = false

    // Clear localStorage
    localStorage.removeItem(this.SESSION_ID_KEY)
    localStorage.removeItem(this.PREFERENCES_KEY)

    console.log('✅ Session cleared')
  }

  /**
   * Get preferences from localStorage (for offline access)
   */
  getStoredPreferences(): UserPreferences | null {
    try {
      const stored = localStorage.getItem(this.PREFERENCES_KEY)
      return stored ? JSON.parse(stored) : null
    } catch (error) {
      console.error('❌ Failed to parse stored preferences:', error)
      return null
    }
  }

  /**
   * Check if session manager is initialized
   */
  isReady(): boolean {
    return this.isInitialized && this.sessionId !== null
  }
}

// Export singleton instance
export const sessionManager = new SessionManager()
