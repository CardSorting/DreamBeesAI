# DreamBeesArt React Frontend

A modern, responsive React TypeScript frontend for the DreamBeesArt Diffusion API, built with Vite and styled with Tailwind CSS.

## 🚀 Quick Start

### Prerequisites
- **Node.js 18+** - [Download here](https://nodejs.org/)
- **npm** (comes with Node.js)
- **DreamBeesArt API Backend** running on port 8000

### Installation & Setup

1. **Install dependencies**:
   ```bash
   cd frontend
   npm install
   ```

2. **Start development server**:
   ```bash
   # From the frontend directory
   npm run dev
   
   # Or from project root using the startup script
   python start_frontend.py
   ```

3. **Access the application**:
   - **Frontend**: http://localhost:3000
   - **API Backend**: http://localhost:8000
   - **API Docs**: http://localhost:8000/docs

## 🎯 Full-Stack Development

### Start Both Backend & Frontend
```bash
# From project root - starts both services
python start_fullstack.py
```

This will:
- ✅ Check prerequisites (Node.js, Python)
- 📦 Install frontend dependencies if needed
- 🚀 Start FastAPI backend on port 8000
- 🎨 Start React frontend on port 3000
- 📊 Monitor both services with unified output

## 🏗️ Project Structure

```
frontend/
├── src/
│   ├── components/          # Reusable UI components
│   │   ├── Layout.tsx       # Main layout with navigation
│   │   ├── GenerationForm.tsx    # Image generation form
│   │   ├── ImagePreview.tsx      # Image display & metadata
│   │   ├── GenerationProgress.tsx # Real-time progress
│   │   └── ModelSelector.tsx     # Model selection interface
│   ├── pages/               # Page components
│   │   ├── HomePage.tsx     # Landing page with features
│   │   ├── GeneratePage.tsx # Main generation interface
│   │   ├── ModelsPage.tsx   # Model management
│   │   ├── EnhancePage.tsx  # Image enhancement
│   │   └── StatusPage.tsx   # System monitoring
│   ├── services/            # API integration
│   │   └── api.ts          # Complete API client
│   ├── types/              # TypeScript definitions
│   │   └── api.ts          # API request/response types
│   ├── App.tsx             # Main app with routing
│   ├── main.tsx            # Application entry point
│   └── index.css           # Global styles + Tailwind
├── public/                 # Static assets
├── package.json           # Dependencies & scripts
├── vite.config.ts         # Vite configuration
├── tailwind.config.js     # Tailwind customization
└── tsconfig.json          # TypeScript configuration
```

## 🎨 Features

### 🏠 Home Page
- **Welcome Section**: Brand introduction and quick start guide
- **Feature Overview**: Cards showcasing key capabilities
- **Quick Start Guide**: Step-by-step instructions
- **Call-to-Action**: Direct links to main features

### 🎨 Generate Page
- **Model Selection**: Visual model browser with architecture info
- **Advanced Form**: Comprehensive generation parameters
- **Real-time Progress**: Streaming progress with step indicators
- **Image Preview**: High-quality display with metadata
- **Download Support**: One-click image downloads

### ⚙️ Models Page
- **Model Browser**: Grid layout with architecture badges
- **Detailed Information**: Size, recommendations, settings
- **Hot Switching**: Switch models without restart
- **Performance Stats**: Loading times and memory usage

### ✨ Enhance Page
- **Drag & Drop Upload**: Intuitive file upload interface
- **Enhancement Methods**: Multiple waifu2x algorithms
- **Before/After Comparison**: Side-by-side image display
- **Batch Processing**: Handle multiple images

### 📊 Status Page
- **System Health**: Real-time health monitoring
- **Performance Metrics**: Memory usage, generation times
- **Model Status**: Current model and availability
- **Auto-refresh**: Updates every 30 seconds

## 🎨 UI Components

### Layout System
- **Responsive Sidebar**: Collapsible navigation
- **Status Indicators**: Real-time connection status
- **Mobile Optimized**: Touch-friendly interface

### Form Components
- **Advanced Controls**: Sliders, dropdowns, toggles
- **Validation**: Real-time input validation
- **Tooltips**: Helpful parameter explanations
- **Presets**: Model-specific recommendations

### Image Components
- **High-Quality Preview**: Optimized image display
- **Zoom Modal**: Full-screen image viewing
- **Metadata Display**: Generation parameters and stats
- **Download Integration**: Direct file downloads

### Progress Components
- **Real-time Updates**: Streaming progress indicators
- **Step Visualization**: Clear generation stages
- **Error Handling**: Graceful error display
- **Performance Stats**: Timing and memory info

## 🔧 Configuration

### API Integration
```typescript
// vite.config.ts - Proxy configuration
server: {
  proxy: {
    '/api': {
      target: 'http://localhost:8000',
      changeOrigin: true,
      rewrite: (path) => path.replace(/^\/api/, ''),
    },
  },
}
```

### Environment Variables
Create `.env` in the frontend directory:
```env
VITE_API_BASE_URL=http://localhost:8000
VITE_APP_NAME=DreamBeesArt
VITE_APP_VERSION=1.0.0
```

### Custom Styling
```css
/* tailwind.config.js - Custom theme */
theme: {
  extend: {
    colors: {
      primary: { /* Blue gradient */ },
      secondary: { /* Purple gradient */ },
      accent: { /* Orange gradient */ }
    },
    animation: {
      'fade-in': 'fadeIn 0.5s ease-in-out',
      'slide-up': 'slideUp 0.3s ease-out',
    }
  }
}
```

## 📱 Responsive Design

### Breakpoints
- **Mobile**: 320px - 767px
- **Tablet**: 768px - 1199px  
- **Desktop**: 1200px+

### Mobile Optimizations
- **Touch-friendly**: Large tap targets
- **Optimized Layout**: Stack components vertically
- **Reduced Complexity**: Simplified forms on mobile
- **Fast Loading**: Optimized images and assets

## 🚀 Development

### Available Scripts
```bash
npm run dev          # Start development server
npm run build        # Build for production
npm run preview      # Preview production build
npm run lint         # Run ESLint
npm run type-check   # TypeScript type checking
```

### Adding New Features

#### New Component
```typescript
// src/components/NewComponent.tsx
import { useState } from 'react'

interface NewComponentProps {
  // Define props
}

export default function NewComponent({ }: NewComponentProps) {
  return (
    <div className="card">
      {/* Component content */}
    </div>
  )
}
```

#### New Page
```typescript
// src/pages/NewPage.tsx
export default function NewPage() {
  return (
    <div className="space-y-6">
      <h1>New Page</h1>
      {/* Page content */}
    </div>
  )
}

// Add to src/App.tsx
<Route path="/new-page" element={<NewPage />} />
```

#### API Integration
```typescript
// src/services/api.ts
static async newEndpoint(): Promise<ResponseType> {
  const response = await api.get<ResponseType>('/new-endpoint')
  return response.data
}
```

## 🎨 Styling Guide

### Component Classes
```css
/* Button variants */
.btn-primary    /* Primary blue button */
.btn-secondary  /* Gray button */
.btn-outline    /* Outlined button */
.btn-danger     /* Red button */

/* Card components */
.card           /* Base card styling */
.card-header    /* Card header */
.card-body      /* Card content */
.card-footer    /* Card footer */

/* Badges */
.badge-primary  /* Blue badge */
.badge-success  /* Green badge */
.badge-warning  /* Yellow badge */
.badge-error    /* Red badge */
```

### Color Scheme
- **Primary**: Blue (#0ea5e9) - Main actions
- **Secondary**: Purple (#d946ef) - Secondary actions
- **Accent**: Orange (#f97316) - Highlights
- **Success**: Green (#10b981) - Success states
- **Warning**: Yellow (#f59e0b) - Warnings
- **Error**: Red (#ef4444) - Errors

## 🔧 Build & Deployment

### Production Build
```bash
npm run build
```

### Deployment Options

#### Vercel
```bash
npm run build
# Deploy dist/ folder to Vercel
```

#### Netlify
```bash
npm run build
# Deploy dist/ folder to Netlify
```

#### Docker
```dockerfile
FROM node:18-alpine
WORKDIR /app
COPY package*.json ./
RUN npm ci --only=production
COPY . .
RUN npm run build
EXPOSE 3000
CMD ["npm", "run", "preview"]
```

## 🧪 Testing

### Type Checking
```bash
npm run type-check
```

### Linting
```bash
npm run lint
```

### Manual Testing
1. **Start both services**: `python start_fullstack.py`
2. **Test all pages**: Navigate through all routes
3. **Test generation**: Create images with different models
4. **Test enhancement**: Upload and enhance images
5. **Test responsiveness**: Check mobile/tablet views

## 🐛 Troubleshooting

### Common Issues

#### Port Already in Use
```bash
# Kill process on port 3000
lsof -ti:3000 | xargs kill -9

# Or use different port
npm run dev -- --port 3001
```

#### Dependencies Issues
```bash
# Clear cache and reinstall
rm -rf node_modules package-lock.json
npm install
```

#### API Connection Issues
- Check backend is running on port 8000
- Verify proxy configuration in `vite.config.ts`
- Check CORS settings in FastAPI backend

#### Build Issues
```bash
# Clear build cache
rm -rf dist
npm run build
```

## 📚 API Integration

### Available Endpoints
- `GET /health` - Health check
- `GET /models` - List models
- `POST /generate` - Generate image
- `POST /generate/stream` - Stream generation
- `POST /enhance` - Enhance image
- `GET /status` - System status

### Error Handling
```typescript
try {
  const result = await DreamBeesArtAPI.generateImage(request)
  // Handle success
} catch (error) {
  // Handle error
  toast.error(error.message)
}
```

### Type Safety
All API calls are fully typed with TypeScript:
```typescript
interface ImageGenerationRequest {
  prompt: string
  width: number
  height: number
  // ... other parameters
}
```

## 🚀 Performance

### Optimizations
- **Code Splitting**: Automatic route-based splitting
- **Image Optimization**: Lazy loading and compression
- **Bundle Analysis**: Optimized bundle size
- **Caching**: Aggressive caching strategies

### Loading States
- **Skeleton Screens**: Smooth loading experience
- **Progress Indicators**: Real-time progress updates
- **Error Boundaries**: Graceful error handling

## 📖 Documentation

### Component Documentation
Each component includes:
- Props interface
- Usage examples
- Styling guidelines
- Accessibility notes

### API Documentation
- Complete type definitions
- Request/response examples
- Error handling patterns
- Integration guides

## 🤝 Contributing

### Development Workflow
1. **Fork repository**
2. **Create feature branch**
3. **Make changes**
4. **Test thoroughly**
5. **Submit pull request**

### Code Style
- **TypeScript**: Strict type checking
- **ESLint**: Automated linting
- **Prettier**: Code formatting
- **Tailwind**: Utility-first CSS

## 📄 License

This project is licensed under the MIT License.

---

**Happy Developing! 🎨✨**
