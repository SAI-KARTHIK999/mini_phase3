# Design System Consistency Guide

## Overview
This document outlines the consistent design theme and styling patterns used throughout the application.

## Theme: Executive Dark Mode

### Color Palette

#### Backgrounds
- `--bg-primary`: #0F0F0F (Main background)
- `--bg-secondary`: #1A1A1A (Secondary background)
- `--bg-elevated`: #242424 (Elevated surfaces)
- `--bg-card`: #1A1A1A (Card backgrounds)

#### Accent Colors (Royal Gold & Bronze)
- `--accent-gold`: #D4AF37 (Primary accent)
- `--accent-bronze`: #B45309 (Secondary accent)
- `--accent-gold-hover`: #E5C158 (Gold hover state)
- `--accent-bronze-hover`: #C56410 (Bronze hover state)

#### Text Colors
- `--text-primary`: #F5F5F5 (Primary text)
- `--text-secondary`: #D1D5DB (Secondary text)
- `--text-muted`: #9CA3AF (Muted text)

#### Steel Gray Tones
- `--steel-gray`: #9CA3AF
- `--steel-gray-light`: #B8BFC7
- `--steel-gray-dark`: #6B7280

#### Semantic Colors
- `--success`: #10B981
- `--warning`: #F59E0B
- `--danger`: #EF4444
- `--info`: #3B82F6

#### Borders
- `--border-subtle`: rgba(212, 175, 55, 0.1)
- `--border-medium`: rgba(212, 175, 55, 0.2)
- `--border-strong`: rgba(212, 175, 55, 0.3)

#### Shadows
- `--shadow-sm`: 0 2px 8px rgba(0, 0, 0, 0.4)
- `--shadow-md`: 0 4px 16px rgba(0, 0, 0, 0.5)
- `--shadow-lg`: 0 8px 32px rgba(0, 0, 0, 0.6)
- `--shadow-gold`: 0 4px 20px rgba(212, 175, 55, 0.15)
- `--shadow-bronze`: 0 4px 20px rgba(180, 83, 9, 0.15)

### Design Tokens

#### Spacing
- Use consistent padding: 1rem, 1.5rem, 2rem, 2.5rem
- Consistent gaps: 0.5rem, 0.75rem, 1rem, 1.5rem, 2rem

#### Border Radius
- `--radius`: 12px (standard)
- Cards: 16px-20px
- Buttons: 8px-12px

#### Transitions
- `--transition`: all 0.3s cubic-bezier(0.4, 0, 0.2, 1)

### Component Patterns

#### Buttons
- **Primary**: Gold-bronze gradient with dark text
- **Secondary**: Elevated background with gold border on hover
- **Destructive**: Red background
- **Ghost**: Transparent with subtle border

#### Cards
- Dark background with subtle gold border
- Gold gradient top border (2-3px)
- Consistent padding: 1.5rem-2.5rem
- Shadow: `--shadow-md` or `--shadow-lg`

#### Typography
- Headings: Font weight 700-800
- Body: Font weight 400-500
- Letter spacing: -0.02em for large headings

### Updated Components

✅ **ResumeUpload.css** - Updated to match executive dark theme
✅ **ConsentModal.css** - Updated CSS variables to match theme

### Remaining Work

⚠️ **App.css** - Contains many instances of old variables (`--fg`, `--primary`, `--muted`) that should be updated to match the theme variables.

**Variable Mapping:**
- `var(--fg)` → `var(--text-primary)`
- `var(--primary)` → `var(--accent-gold)`
- `var(--muted)` → `var(--text-muted)`

### Best Practices

1. **Always use CSS variables** from the theme instead of hardcoded colors
2. **Consistent spacing** using the defined spacing scale
3. **Gold accents** for interactive elements and highlights
4. **Dark backgrounds** with subtle borders
5. **Smooth transitions** for all interactive elements
6. **Consistent shadows** using the defined shadow tokens

### Component Checklist

When creating or updating components, ensure:
- [ ] Uses theme CSS variables
- [ ] Follows spacing guidelines
- [ ] Uses consistent border radius
- [ ] Implements smooth transitions
- [ ] Uses appropriate shadows
- [ ] Gold accents for interactive elements
- [ ] Dark theme compatible
- [ ] Responsive design considerations



