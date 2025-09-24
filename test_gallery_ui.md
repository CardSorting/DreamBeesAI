# Gallery UI Testing Guide

## Testing Skeleton Loading

1. **Open the gallery page** (`/gallery`)
2. **Check skeleton loading**: You should see 8 skeleton placeholder cards with:
   - Gray rectangular placeholders for images
   - Gray rectangular placeholders for text
   - Gray rectangular placeholders for buttons
   - Smooth animations with staggered delays

## Testing Error States

### 404 Error (Server Not Running)
1. **Stop the backend server**
2. **Navigate to gallery page**
3. **Expected behavior**:
   - Skeleton loading appears first
   - Error state shows with helpful message
   - Troubleshooting tips are displayed
   - "Try Again" button is available

### Network Error
1. **Disconnect internet**
2. **Navigate to gallery page**
3. **Expected behavior**:
   - Network-specific error message
   - Helpful troubleshooting tips
   - Retry functionality

### Empty Gallery
1. **Ensure backend is running**
2. **Navigate to gallery page**
3. **Expected behavior** (if no images saved):
   - Empty state with helpful message
   - Call-to-action button to generate images
   - No error messages

## Testing Image Loading

### Successful Image Load
1. **Generate and save some images**
2. **Navigate to gallery page**
3. **Expected behavior**:
   - Images load in responsive grid
   - Hover effects work
   - Creation dates are displayed
   - Modal view works when clicking images

### Image Load Failure
1. **Manually delete an image file from the generated folder**
2. **Navigate to gallery page**
3. **Expected behavior**:
   - Failed images show error placeholder
   - Other images still load normally
   - Modal shows error placeholder for failed images

## Testing Responsive Design

### Mobile (320px)
- 1 column layout
- Touch-friendly buttons
- Readable text sizes

### Tablet (768px)
- 2-3 column layout
- Balanced spacing

### Desktop (1024px+)
- 4-5 column layout
- Hover effects
- Optimal spacing

## Performance Testing

1. **Large number of images** (50+):
   - Lazy loading should work
   - Smooth scrolling
   - No memory leaks

2. **Slow network**:
   - Skeleton loading appears quickly
   - Graceful degradation
   - Loading states are clear
