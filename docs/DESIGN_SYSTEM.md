# RentStay Design System

## Brand Identity

### Logo & Name
- **Platform Name**: RentStay
- **Tagline**: "360° Housing Solutions"
- **Brand Voice**: Professional, Trustworthy, Modern, User-friendly

---

## Color Palette

### Primary Colors
**Sky Blue** - Main brand color representing trust, clarity, and professionalism

```css
primary-50:  #F0F9FF  /* Very light blue - backgrounds */
primary-100: #E0F2FE  /* Light blue - hover states */
primary-200: #BAE6FD  /* Soft blue */
primary-300: #7DD3FC  /* Medium light blue */
primary-400: #38BDF8  /* Bright sky blue */
primary-500: #0EA5E9  /* PRIMARY - Main brand color */
primary-600: #0284C7  /* Darker blue - hover states */
primary-700: #0369A1  /* Deep blue */
primary-800: #075985  /* Very deep blue */
primary-900: #0C4A6E  /* Darkest blue */
```

### Accent Colors
**Amber** - Secondary color for CTAs and highlights

```css
accent-50:  #FFFBEB  /* Very light amber */
accent-100: #FEF3C7  /* Light amber */
accent-200: #FDE68A  /* Soft amber */
accent-300: #FCD34D  /* Medium amber */
accent-400: #FBBF24  /* Bright amber */
accent-500: #F59E0B  /* ACCENT - Main accent color */
accent-600: #D97706  /* Dark amber */
accent-700: #B45309  /* Deeper amber */
accent-800: #92400E  /* Very dark amber */
```

### Neutral Colors
**Dark Slate** - Text and UI elements

```css
dark-50:  #F8FAFC  /* Almost white */
dark-100: #F1F5F9  /* Very light gray */
dark-200: #E2E8F0  /* Light gray - borders */
dark-300: #CBD5E1  /* Medium light gray */
dark-400: #94A3B8  /* Medium gray - muted text */
dark-500: #64748B  /* Gray - secondary text */
dark-600: #475569  /* Dark gray */
dark-700: #334155  /* Darker gray */
dark-800: #1E293B  /* DARK - Main text color */
dark-900: #0F172A  /* Darkest - headings */
```

### Semantic Colors

```css
/* Success */
success: #10B981 (Green)

/* Warning */
warning: #F59E0B (Amber)

/* Error/Danger */
error: #EF4444 (Red)

/* Info */
info: #0EA5E9 (Primary blue)
```

---

## Typography

### Font Families

```css
/* Headings & Display Text */
font-display: 'Poppins', sans-serif

/* Body Text */
font-sans: 'Inter', system-ui, sans-serif

/* Code/Monospace (if needed) */
font-mono: 'Fira Code', monospace
```

### Font Weights

```css
light: 300
normal: 400
medium: 500
semibold: 600
bold: 700
extrabold: 800
```

### Type Scale

```css
text-xs:   0.75rem (12px)
text-sm:   0.875rem (14px)
text-base: 1rem (16px)
text-lg:   1.125rem (18px)
text-xl:   1.25rem (20px)
text-2xl:  1.5rem (24px)
text-3xl:  1.875rem (30px)
text-4xl:  2.25rem (36px)
text-5xl:  3rem (48px)
text-6xl:  3.75rem (60px)
```

### Line Heights

```css
leading-tight:  1.25
leading-normal: 1.5
leading-relaxed: 1.75
```

---

## Spacing System

Using 4px base unit (Tailwind default):

```css
0:    0px
0.5:  2px
1:    4px
1.5:  6px
2:    8px
3:    12px
4:    16px
5:    20px
6:    24px
8:    32px
10:   40px
12:   48px
16:   64px
20:   80px
24:   96px
32:   128px
```

---

## Border Radius

```css
rounded-sm:   0.125rem (2px)
rounded:      0.25rem (4px)
rounded-md:   0.375rem (6px)
rounded-lg:   0.5rem (8px)
rounded-xl:   1rem (16px)
rounded-2xl:  1.5rem (24px)
rounded-full: 9999px
```

---

## Shadows

```css
/* Soft shadow for cards and modals */
shadow-soft: 0 2px 15px -3px rgba(14, 165, 233, 0.1),
             0 10px 20px -2px rgba(14, 165, 233, 0.05)

/* Standard card shadow */
shadow-card: 0 1px 3px 0 rgba(0, 0, 0, 0.1),
             0 1px 2px -1px rgba(0, 0, 0, 0.1)

/* Elevated elements */
shadow-md: 0 4px 6px -1px rgba(0, 0, 0, 0.1),
           0 2px 4px -2px rgba(0, 0, 0, 0.1)

/* Floating elements */
shadow-lg: 0 10px 15px -3px rgba(0, 0, 0, 0.1),
           0 4px 6px -4px rgba(0, 0, 0, 0.1)
```

---

## Component Styles

### Buttons

#### Primary Button
```jsx
className="btn btn-primary"
// Sky blue background, white text
```

#### Secondary Button
```jsx
className="btn btn-secondary"
// White background, bordered, dark text
```

#### Accent Button
```jsx
className="btn btn-accent"
// Amber background, white text
```

#### Sizes
```jsx
className="btn btn-lg"  // Large button
className="btn"         // Default
className="btn btn-sm"  // Small button
```

---

### Cards

```jsx
className="card"
// White background, rounded corners, soft shadow
```

---

### Form Inputs

```jsx
// Label
className="label"

// Input field
className="input"

// Textarea
className="input"

// Select
className="input"
```

---

### Badges

```jsx
className="badge badge-primary"   // Blue badge
className="badge badge-success"   // Green badge
className="badge badge-warning"   // Yellow badge
className="badge badge-danger"    // Red badge
```

---

## Layout

### Container
```jsx
className="container-custom"
// Max-width container with responsive padding
```

### Grid System
Using Tailwind's grid utilities:

```jsx
// 12-column grid
className="grid grid-cols-12 gap-6"

// Responsive columns
className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6"
```

---

## Icons

Using **Lucide React** icon library

### Common Icons
- Home: `<Home />`
- Search: `<Search />`
- User: `<User />`
- Heart: `<Heart />`
- MapPin: `<MapPin />`
- Calendar: `<Calendar />`
- DollarSign: `<DollarSign />`
- Bell: `<Bell />`
- Settings: `<Settings />`
- LogOut: `<LogOut />`

### Sizing
```jsx
size={16}  // Small icons
size={20}  // Default
size={24}  // Medium
size={32}  // Large
```

---

## Responsive Breakpoints

```css
sm:  640px  /* Small devices (tablets) */
md:  768px  /* Medium devices */
lg:  1024px /* Large devices (desktops) */
xl:  1280px /* Extra large devices */
2xl: 1536px /* 2X large devices */
```

---

## Animation & Transitions

### Durations
```css
transition-75:   75ms
transition-100:  100ms
transition-150:  150ms
transition-200:  200ms  /* Default */
transition-300:  300ms
transition-500:  500ms
```

### Easing
```css
ease-linear
ease-in
ease-out
ease-in-out
```

---

## Accessibility

### Focus States
All interactive elements must have visible focus indicators:

```css
focus:outline-none
focus:ring-2
focus:ring-primary/50
focus:border-primary
```

### Color Contrast
- All text must meet WCAG AA standards (4.5:1 ratio for normal text)
- Large text (18px+) must meet 3:1 ratio

### Screen Readers
- Use semantic HTML
- Include alt text for images
- Use ARIA labels where necessary

---

## Usage Examples

### Property Card
```jsx
<div className="card hover:shadow-lg transition-shadow">
  <img src={image} alt={title} className="w-full h-48 object-cover rounded-t-xl" />
  <div className="p-4">
    <h3 className="text-xl font-display font-semibold text-dark-900">{title}</h3>
    <p className="text-dark-600 mt-2">{description}</p>
    <div className="flex items-center justify-between mt-4">
      <span className="text-2xl font-bold text-primary">₦{price}</span>
      <button className="btn btn-primary">View Details</button>
    </div>
  </div>
</div>
```

### Search Bar
```jsx
<div className="relative">
  <input
    type="text"
    placeholder="Search properties..."
    className="input pl-10"
  />
  <Search className="absolute left-3 top-1/2 -translate-y-1/2 text-dark-400" size={20} />
</div>
```

---

## Design Principles

1. **Consistency**: Use established patterns across all pages
2. **Clarity**: Clear visual hierarchy and typography
3. **Efficiency**: Minimize clicks to complete tasks
4. **Trust**: Professional appearance builds confidence
5. **Accessibility**: Usable by everyone, regardless of ability
6. **Mobile-First**: Optimize for mobile, enhance for desktop

---

## File Organization

```
src/
├── components/
│   ├── common/        # Buttons, inputs, cards, etc.
│   ├── layout/        # Header, footer, sidebar
│   ├── property/      # Property-specific components
│   ├── auth/          # Login, register forms
│   └── dashboard/     # Dashboard components
├── pages/             # Page components
├── assets/            # Images, icons
└── index.css          # Global styles with Tailwind
```

---

## Brand Assets

### Logo Specifications
- Minimum size: 120px width
- Clear space: 20px on all sides
- Primary logo: Sky blue (#0EA5E9)
- Light backgrounds: Use primary color
- Dark backgrounds: Use white

### Imagery Guidelines
- High-quality property photos
- Consistent aspect ratios (16:9 or 4:3)
- Natural lighting preferred
- Show property features clearly

---

This design system ensures visual consistency, brand recognition, and excellent user experience across the entire RentStay platform.
