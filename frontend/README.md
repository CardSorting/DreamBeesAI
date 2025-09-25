# DreamBeesArt Frontend

A modern React TypeScript frontend for the DreamBeesArt Diffusion API, built with Vite and styled with Tailwind CSS.

## 🚀 Features

- **Modern React 18** with TypeScript
- **Vite** for fast development and building
- **Tailwind CSS** for responsive styling
- **Framer Motion** for smooth animations
- **React Router** for navigation
- **Axios** for API communication
- **React Hot Toast** for notifications
- **React Dropzone** for file uploads

## 📋 Prerequisites

- Node.js 18+ 
- npm or yarn
- DreamBeesArt API backend running on port 8000

## 🛠️ Installation

1. **Install dependencies**:
   ```bash
   cd frontend
   npm install
   ```

2. **Start the development server**:
   ```bash
   npm run dev
   ```

3. **Access the application**:
   - Frontend: http://localhost:3000
   - API Backend: http://localhost:8000

## 📚 Available Scripts

- `npm run dev` - Start development server
- `npm run build` - Build for production
- `npm run preview` - Preview production build
- `npm run lint` - Run ESLint
- `npm run type-check` - Run TypeScript type checking

## 🏗️ Project Structure

```
frontend/
├── src/
│   ├── components/          # Reusable UI components
│   │   ├── Layout.tsx       # Main layout with navigation
│   │   ├── GenerationForm.tsx
│   │   ├── ImagePreview.tsx
│   │   ├── GenerationProgress.tsx
│   │   └── ModelSelector.tsx
│   ├── pages/               # Page components
│   │   ├── HomePage.tsx     # Landing page
│   │   ├── GeneratePage.tsx # Image generation
│   │   ├── ModelsPage.tsx   # Model management
│   │   ├── EnhancePage.tsx  # Image enhancement
│   │   └── StatusPage.tsx   # System monitoring
│   ├── services/            # API services
│   │   └── api.ts          # API client
│   ├── types/              # TypeScript type definitions
│   │   └── api.ts          # API types
│   ├── App.tsx             # Main app component
│   ├── main.tsx            # App entry point
│   └── index.css           # Global styles
├── public/                 # Static assets
├── package.json
├── vite.config.ts          # Vite configuration
├── tailwind.config.js      # Tailwind configuration
└── tsconfig.json           # TypeScript configuration
```

## 🎨 UI Components

### Layout
- Responsive sidebar navigation
- Status indicators
- Mobile-friendly design

### Generation Form
- Advanced parameter controls
- Model-specific recommendations
- Real-time validation

### Image Preview
- High-quality image display
- Metadata information
- Download functionality
- Zoom modal

### Progress Tracking
- Real-time generation progress
- Step-by-step updates
- Error handling

### Model Management
- Visual model selection
- Architecture information
- Performance statistics

## 🔧 Configuration

### API Configuration
The frontend is configured to proxy API requests to the backend:

```typescript
// vite.config.ts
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
Create a `.env` file in the frontend directory:

```env
VITE_API_BASE_URL=http://localhost:8000
VITE_APP_NAME=DreamBeesArt
```

## 🎯 Key Features

### Image Generation
- Multiple model support (SD1.5, SDXL, V-pred)
- Advanced parameter controls
- Real-time streaming progress
- Batch generation support

### Model Management
- Visual model browser
- Hot model switching
- Performance monitoring
- Architecture-specific settings

### Image Enhancement
- Drag-and-drop upload
- Multiple enhancement methods
- Before/after comparison
- Batch processing

### System Monitoring
- Real-time health checks
- Performance metrics
- Memory usage tracking
- Error reporting

## 📱 Responsive Design

The frontend is fully responsive and works on:
- Desktop (1200px+)
- Tablet (768px - 1199px)
- Mobile (320px - 767px)

## 🚀 Production Build

1. **Build the application**:
   ```bash
   npm run build
   ```

2. **Preview the build**:
   ```bash
   npm run preview
   ```

3. **Deploy the `dist` folder** to your hosting service.

## 🔧 Development

### Adding New Components
1. Create component in `src/components/`
2. Export from component file
3. Import and use in pages

### Adding New Pages
1. Create page in `src/pages/`
2. Add route in `src/App.tsx`
3. Add navigation item in `src/components/Layout.tsx`

### API Integration
1. Add types in `src/types/api.ts`
2. Add API methods in `src/services/api.ts`
3. Use in components with proper error handling

## 🎨 Styling

The project uses Tailwind CSS with custom components:

```css
/* Custom component classes */
.btn-primary { /* ... */ }
.card { /* ... */ }
.badge { /* ... */ }
```

### Color Scheme
- Primary: Blue (#0ea5e9)
- Secondary: Purple (#d946ef)
- Accent: Orange (#f97316)
- Success: Green (#10b981)
- Error: Red (#ef4444)
- Warning: Yellow (#f59e0b)

## 🧪 Testing

```bash
# Run type checking
npm run type-check

# Run linting
npm run lint
```

## 🚀 Deployment

### Vercel
```bash
npm run build
# Deploy dist folder to Vercel
```

### Netlify
```bash
npm run build
# Deploy dist folder to Netlify
```

### Docker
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

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests if applicable
5. Submit a pull request

## 📄 License

This project is licensed under the MIT License.

## 🆘 Support

For support and questions:
- Check the API documentation
- Review the component examples
- Open an issue on GitHub

---

**Happy Coding! 🎨✨**
