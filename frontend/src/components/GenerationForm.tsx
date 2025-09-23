import { useState } from 'react'
import { RefreshCw, Info } from 'lucide-react'
import { GenerationFormData, ModelInfo } from '../types/api'

interface GenerationFormProps {
  formData: GenerationFormData
  onChange: (field: keyof GenerationFormData, value: any) => void
  selectedModel: ModelInfo | null
  showAdvanced: boolean
  onRandomSeed: () => void
}

export default function GenerationForm({
  formData,
  onChange,
  selectedModel,
  showAdvanced,
  onRandomSeed,
}: GenerationFormProps) {
  const [showTooltip, setShowTooltip] = useState<string | null>(null)

  const schedulers = [
    'DPM++ 2M',
    'Euler a',
    'Euler',
    'DDIM',
    'LMS',
    'DPM++ SDE',
  ]

  const waifu2xMethods = [
    { value: 'noise_scale', label: 'Noise + Scale' },
    { value: 'edge_directed', label: 'Edge Directed' },
    { value: 'texture_synthesis', label: 'Texture Synthesis' },
    { value: 'hybrid', label: 'Hybrid' },
  ]

  const waifu2xStyles = [
    { value: 'art', label: 'Art' },
    { value: 'photo', label: 'Photo' },
    { value: 'face', label: 'Face' },
  ]

  const resolutions = selectedModel?.recommended_resolutions || [
    { label: '512x512', width: 512, height: 512 },
    { label: '768x768', width: 768, height: 768 },
    { label: '1024x1024', width: 1024, height: 1024 },
  ]

  const Tooltip = ({ content, field }: { content: string; field: string }) => (
    <div className="relative inline-block ml-2">
      <button
        onMouseEnter={() => setShowTooltip(field)}
        onMouseLeave={() => setShowTooltip(null)}
        className="text-gray-400 hover:text-gray-600"
      >
        <Info className="h-4 w-4" />
      </button>
      {showTooltip === field && (
        <div className="absolute bottom-full left-1/2 transform -translate-x-1/2 mb-2 px-3 py-2 bg-gray-900 text-white text-sm rounded-lg shadow-lg z-10 max-w-xs">
          {content}
          <div className="absolute top-full left-1/2 transform -translate-x-1/2 border-4 border-transparent border-t-gray-900" />
        </div>
      )}
    </div>
  )

  return (
    <div className="space-y-6">
      {/* Prompt */}
      <div>
        <label className="label">
          Prompt
          <Tooltip content="Describe the image you want to generate. Be specific and detailed for better results." field="prompt" />
        </label>
        <textarea
          value={formData.prompt}
          onChange={(e) => onChange('prompt', e.target.value)}
          placeholder="A beautiful landscape with mountains and a lake, digital art..."
          className="input min-h-[100px] resize-none"
          rows={3}
        />
      </div>

      {/* Negative Prompt */}
      <div>
        <label className="label">
          Negative Prompt
          <Tooltip content="Describe what you don't want in the image to avoid unwanted elements." field="negative_prompt" />
        </label>
        <textarea
          value={formData.negative_prompt}
          onChange={(e) => onChange('negative_prompt', e.target.value)}
          placeholder="blurry, low quality, distorted, ugly..."
          className="input min-h-[80px] resize-none"
          rows={2}
        />
      </div>

      {/* Resolution */}
      <div>
        <label className="label">
          Resolution
          <Tooltip content="Image dimensions. Must be multiples of 8 for SD models." field="resolution" />
        </label>
        <div className="grid grid-cols-2 gap-4">
          <div>
            <label className="text-sm text-gray-600">Width</label>
            <input
              type="number"
              value={formData.width}
              onChange={(e) => onChange('width', Math.max(64, Math.floor(parseInt(e.target.value) / 8) * 8))}
              className="input"
              min="64"
              max="2048"
              step="8"
            />
          </div>
          <div>
            <label className="text-sm text-gray-600">Height</label>
            <input
              type="number"
              value={formData.height}
              onChange={(e) => onChange('height', Math.max(64, Math.floor(parseInt(e.target.value) / 8) * 8))}
              className="input"
              min="64"
              max="2048"
              step="8"
            />
          </div>
        </div>
        <div className="mt-2 flex flex-wrap gap-2">
          {resolutions.slice(0, 6).map((res) => (
            <button
              key={res.label}
              onClick={() => {
                onChange('width', res.width)
                onChange('height', res.height)
              }}
              className={`btn-sm ${formData.width === res.width && formData.height === res.height ? 'btn-primary' : 'btn-outline'}`}
            >
              {res.label}
            </button>
          ))}
        </div>
      </div>

      {/* Steps and CFG */}
      <div className="grid grid-cols-2 gap-4">
        <div>
          <label className="label">
            Steps
            <Tooltip content="Number of denoising steps. More steps = higher quality but slower generation." field="steps" />
          </label>
          <input
            type="number"
            value={formData.num_inference_steps}
            onChange={(e) => onChange('num_inference_steps', parseInt(e.target.value))}
            className="input"
            min="1"
            max="100"
          />
          {selectedModel && (
            <p className="text-xs text-gray-500 mt-1">
              Recommended: {selectedModel.recommended_steps.default}
            </p>
          )}
        </div>
        <div>
          <label className="label">
            CFG Scale
            <Tooltip content="How closely to follow the prompt. Higher values = more prompt adherence." field="cfg" />
          </label>
          <input
            type="number"
            value={formData.guidance_scale}
            onChange={(e) => onChange('guidance_scale', parseFloat(e.target.value))}
            className="input"
            min="1"
            max="20"
            step="0.1"
          />
          {selectedModel && (
            <p className="text-xs text-gray-500 mt-1">
              Recommended: {selectedModel.recommended_cfg.default}
            </p>
          )}
        </div>
      </div>

      {/* Seed */}
      <div>
        <label className="label">
          Seed
          <Tooltip content="Random seed for reproducible results. Leave empty for random generation." field="seed" />
        </label>
        <div className="flex gap-2">
          <input
            type="number"
            value={formData.seed}
            onChange={(e) => onChange('seed', e.target.value)}
            placeholder="Random"
            className="input flex-1"
            min="0"
            max="2147483647"
          />
          <button
            onClick={onRandomSeed}
            className="btn-outline"
          >
            <RefreshCw className="h-4 w-4" />
          </button>
        </div>
      </div>

      {/* Scheduler */}
      <div>
        <label className="label">
          Scheduler
          <Tooltip content="Sampling method affects generation speed and quality." field="scheduler" />
        </label>
        <select
          value={formData.scheduler}
          onChange={(e) => onChange('scheduler', e.target.value)}
          className="input"
        >
          {schedulers.map((scheduler) => (
            <option key={scheduler} value={scheduler}>
              {scheduler}
            </option>
          ))}
        </select>
      </div>

      {showAdvanced && (
        <>
          {/* LoRA Scale (SDXL only) */}
          {selectedModel?.architecture === 'sdxl' && (
            <div>
              <label className="label">
                LoRA Scale
                <Tooltip content="LoRA adapter strength. Range: -3 to 3. Positive increases details, negative reduces." field="lora" />
              </label>
              <input
                type="number"
                value={formData.lora_scale}
                onChange={(e) => onChange('lora_scale', e.target.value)}
                className="input"
                min="-3"
                max="3"
                step="0.1"
              />
            </div>
          )}

          {/* Waifu2x Settings */}
          <div className="border-t pt-6">
            <h3 className="text-lg font-medium text-gray-900 mb-4">Waifu2x Enhancement</h3>
            
            <div className="space-y-4">
              <div className="flex items-center">
                <input
                  type="checkbox"
                  id="enable_waifu2x"
                  checked={formData.enable_waifu2x}
                  onChange={(e) => onChange('enable_waifu2x', e.target.checked)}
                  className="h-4 w-4 text-primary-600 focus:ring-primary-500 border-gray-300 rounded"
                />
                <label htmlFor="enable_waifu2x" className="ml-2 text-sm font-medium text-gray-700">
                  Enable Waifu2x Enhancement
                </label>
              </div>

              {formData.enable_waifu2x && (
                <div className="grid grid-cols-2 gap-4">
                  <div>
                    <label className="label">Method</label>
                    <select
                      value={formData.waifu2x_method}
                      onChange={(e) => onChange('waifu2x_method', e.target.value)}
                      className="input"
                    >
                      {waifu2xMethods.map((method) => (
                        <option key={method.value} value={method.value}>
                          {method.label}
                        </option>
                      ))}
                    </select>
                  </div>
                  <div>
                    <label className="label">Style</label>
                    <select
                      value={formData.waifu2x_style}
                      onChange={(e) => onChange('waifu2x_style', e.target.value)}
                      className="input"
                    >
                      {waifu2xStyles.map((style) => (
                        <option key={style.value} value={style.value}>
                          {style.label}
                        </option>
                      ))}
                    </select>
                  </div>
                </div>
              )}

              {formData.enable_waifu2x && (
                <div className="grid grid-cols-2 gap-4">
                  <div>
                    <label className="label">Noise Level</label>
                    <input
                      type="range"
                      min="0"
                      max="3"
                      value={formData.waifu2x_noise_level}
                      onChange={(e) => onChange('waifu2x_noise_level', parseInt(e.target.value))}
                      className="w-full"
                    />
                    <div className="flex justify-between text-xs text-gray-500 mt-1">
                      <span>0</span>
                      <span>3</span>
                    </div>
                  </div>
                  <div>
                    <label className="label">Scale Factor</label>
                    <input
                      type="range"
                      min="1"
                      max="4"
                      step="0.5"
                      value={formData.waifu2x_scale}
                      onChange={(e) => onChange('waifu2x_scale', parseFloat(e.target.value))}
                      className="w-full"
                    />
                    <div className="flex justify-between text-xs text-gray-500 mt-1">
                      <span>1x</span>
                      <span>4x</span>
                    </div>
                  </div>
                </div>
              )}

              {formData.enable_waifu2x && (
                <div className="flex items-center">
                  <input
                    type="checkbox"
                    id="waifu2x_tta"
                    checked={formData.waifu2x_tta}
                    onChange={(e) => onChange('waifu2x_tta', e.target.checked)}
                    className="h-4 w-4 text-primary-600 focus:ring-primary-500 border-gray-300 rounded"
                  />
                  <label htmlFor="waifu2x_tta" className="ml-2 text-sm font-medium text-gray-700">
                    Enable TTA (Test Time Augmentation)
                  </label>
                </div>
              )}
            </div>
          </div>
        </>
      )}
    </div>
  )
}
