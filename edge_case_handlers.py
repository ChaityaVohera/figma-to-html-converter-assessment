"""
Advanced handlers for tricky Figma-to-CSS conversions
Specifically handles complex borders and gradients
"""

import math
from typing import Dict, List, Optional, Tuple


class AdvancedBorderHandler:
    """Handles complex border scenarios from Figma"""
    
    @staticmethod
    def handle_dashed_border(node: Dict, stroke: Dict) -> Dict[str, str]:
        """Convert Figma dashed strokes to CSS"""
        styles = {}
        
        if 'strokeDashes' in node:
            dashes = node['strokeDashes']
            if dashes:
                # CSS border doesn't support custom dash patterns well
                # Use SVG or background gradient technique
                styles['border-style'] = 'dashed'
                
                # If uniform dashes, we can approximate
                if len(dashes) == 1:
                    # Single dash length
                    styles['border-width'] = f"{node.get('strokeWeight', 1)}px"
                elif len(dashes) == 2:
                    # Dash and gap - CSS has limited support
                    # Consider using SVG background instead
                    pass
        
        return styles
    
    @staticmethod
    def handle_gradient_border(strokes: List[Dict], weight: float) -> Dict[str, str]:
        """Create gradient borders using CSS techniques"""
        styles = {}
        
        for stroke in strokes:
            if stroke.get('type') in ['GRADIENT_LINEAR', 'GRADIENT_RADIAL']:
                # CSS doesn't support gradient borders directly
                # Use border-image or pseudo-elements
                
                gradient = GradientHandler.extract_advanced_gradient(stroke)
                if gradient:
                    # Method 1: border-image (better browser support)
                    styles['border-image-source'] = gradient
                    styles['border-image-slice'] = '1'
                    styles['border-width'] = f"{weight}px"
                    styles['border-style'] = 'solid'
                    
                    # Method 2: Using pseudo-element (more flexible)
                    # This would need to be added as a separate rule
                    # with ::before or ::after pseudo-element
        
        return styles
    
    @staticmethod
    def handle_individual_borders(node: Dict) -> Dict[str, str]:
        """Handle different borders on each side"""
        styles = {}
        
        if 'individualStrokeWeights' in node:
            weights = node['individualStrokeWeights']
            styles['border-width'] = (
                f"{weights.get('top', 0)}px "
                f"{weights.get('right', 0)}px "
                f"{weights.get('bottom', 0)}px "
                f"{weights.get('left', 0)}px"
            )
        
        # Handle individual stroke colors/styles per side
        if 'strokes' in node and len(node['strokes']) > 1:
            # Multiple strokes might mean different sides
            # This is complex in CSS - might need box-shadow hack
            pass
        
        return styles
    
    @staticmethod
    def create_rounded_gradient_border(node: Dict) -> str:
        """Generate CSS for rounded corners with gradient borders"""
        # This is particularly tricky - needs creative CSS
        
        corner_radius = node.get('cornerRadius', 0)
        if corner_radius > 0 and 'strokes' in node:
            # Check if we have gradient strokes
            for stroke in node['strokes']:
                if stroke.get('type').startswith('GRADIENT'):
                    # Use a combination of techniques:
                    # 1. Mask for rounded corners
                    # 2. Border-image for gradient
                    # 3. Pseudo-elements for complex cases
                    
                    css = f"""
position: relative;
border-radius: {corner_radius}px;
background-clip: padding-box;

&::before {{
    content: '';
    position: absolute;
    inset: 0;
    border-radius: {corner_radius}px;
    padding: {node.get('strokeWeight', 1)}px;
    background: {GradientHandler.extract_advanced_gradient(stroke)};
    -webkit-mask: linear-gradient(#fff 0 0) content-box, linear-gradient(#fff 0 0);
    mask: linear-gradient(#fff 0 0) content-box, linear-gradient(#fff 0 0);
    -webkit-mask-composite: xor;
    mask-composite: exclude;
}}"""
                    return css
        
        return ""


class GradientHandler:
    """Advanced gradient conversion with proper transforms"""
    
    @staticmethod
    def extract_advanced_gradient(fill: Dict, opacity: float = 1.0) -> str:
        """Enhanced gradient extraction with transform matrix support"""
        gradient_type = fill.get('type')
        gradient_stops = fill.get('gradientStops', [])
        
        if not gradient_stops:
            return ''
        
        # Build color stops with easing
        stops = []
        for i, stop in enumerate(gradient_stops):
            color = ColorHandler.rgba_with_opacity(stop['color'], opacity)
            position = stop['position'] * 100
            
            # Handle color transitions (easing between stops)
            stops.append(f"{color} {position:.2f}%")
        
        stops_str = ', '.join(stops)
        
        if gradient_type == 'GRADIENT_LINEAR':
            angle = GradientHandler.calculate_precise_angle(fill.get('gradientTransform'))
            return f"linear-gradient({angle:.2f}deg, {stops_str})"
        
        elif gradient_type == 'GRADIENT_RADIAL':
            # Handle elliptical gradients and transform
            transform = fill.get('gradientTransform')
            shape = GradientHandler.calculate_radial_shape(transform)
            position = GradientHandler.calculate_radial_position(transform)
            return f"radial-gradient({shape} at {position}, {stops_str})"
        
        elif gradient_type == 'GRADIENT_ANGULAR':
            # Conic gradient with rotation
            transform = fill.get('gradientTransform')
            angle = GradientHandler.calculate_precise_angle(transform)
            return f"conic-gradient(from {angle:.2f}deg, {stops_str})"
        
        elif gradient_type == 'GRADIENT_DIAMOND':
            # CSS doesn't support diamond gradients natively
            # Approximate with radial gradient
            return f"radial-gradient(circle, {stops_str})"
        
        return ''
    
    @staticmethod
    def calculate_precise_angle(transform: Optional[List[List[float]]]) -> float:
        """Calculate gradient angle from 2D transform matrix"""
        if not transform:
            return 0
        
        # Transform matrix: [[a, b, tx], [c, d, ty]]
        # where angle = atan2(c, a) for rotation
        
        a, b = transform[0][0], transform[0][1]
        c, d = transform[1][0], transform[1][1]
        
        # Calculate rotation angle
        angle_rad = math.atan2(b, a)
        angle_deg = math.degrees(angle_rad)
        
        # CSS gradients use different angle system
        # 0deg = bottom to top, 90deg = left to right
        css_angle = (angle_deg + 90) % 360
        
        return css_angle
    
    @staticmethod
    def calculate_radial_shape(transform: Optional[List[List[float]]]) -> str:
        """Determine if radial gradient is circular or elliptical"""
        if not transform:
            return "circle"
        
        # Check scale factors
        scale_x = math.sqrt(transform[0][0]**2 + transform[1][0]**2)
        scale_y = math.sqrt(transform[0][1]**2 + transform[1][1]**2)
        
        if abs(scale_x - scale_y) < 0.01:
            return "circle"
        else:
            # Calculate ellipse dimensions
            return f"ellipse {scale_x*100:.1f}% {scale_y*100:.1f}%"
    
    @staticmethod
    def calculate_radial_position(transform: Optional[List[List[float]]]) -> str:
        """Calculate center position for radial gradient"""
        if not transform or len(transform) < 2:
            return "50% 50%"
        
        # Translation components
        if len(transform[0]) > 2 and len(transform[1]) > 2:
            tx = transform[0][2] * 100
            ty = transform[1][2] * 100
            return f"{tx:.1f}% {ty:.1f}%"
        
        return "50% 50%"
    
    @staticmethod
    def handle_multiple_gradients(fills: List[Dict]) -> str:
        """Layer multiple gradients for complex effects"""
        gradients = []
        
        for fill in fills:
            if not fill.get('visible', True):
                continue
            
            if 'GRADIENT' in fill.get('type', ''):
                gradient = GradientHandler.extract_advanced_gradient(
                    fill, 
                    fill.get('opacity', 1.0)
                )
                if gradient:
                    gradients.append(gradient)
        
        # CSS supports multiple backgrounds
        return ', '.join(gradients) if gradients else ''


class ColorHandler:
    """Advanced color handling with color spaces and opacity"""
    
    @staticmethod
    def rgba_with_opacity(color: Dict, opacity: float) -> str:
        """Convert with proper opacity handling"""
        r = int(color.get('r', 0) * 255)
        g = int(color.get('g', 0) * 255)
        b = int(color.get('b', 0) * 255)
        a = color.get('a', 1.0) * opacity
        
        # Use hex when fully opaque for cleaner CSS
        if a >= 1.0:
            return f"#{r:02x}{g:02x}{b:02x}"
        else:
            return f"rgba({r}, {g}, {b}, {a:.3f})"
    
    @staticmethod
    def handle_color_styles(styles: Dict, node: Dict) -> Dict:
        """Extract color styles from Figma style references"""
        updated_styles = styles.copy()
        
        # Handle fill style references
        if 'fillStyleId' in node:
            # This would need access to document styles
            # Placeholder for style resolution
            pass
        
        # Handle gradient fills with color adjustments
        if 'fills' in node:
            for fill in node['fills']:
                if fill.get('type') == 'SOLID':
                    # Check for color adjustments (hue, saturation, etc.)
                    if 'imageTransform' in fill:
                        # Apply color matrix transformations
                        pass
        
        return updated_styles


class EffectsHandler:
    """Handle complex effects and filters"""
    
    @staticmethod
    def create_complex_shadow(effects: List[Dict]) -> str:
        """Create layered shadows for depth"""
        shadows = []
        
        for effect in effects:
            if not effect.get('visible', True):
                continue
            
            effect_type = effect.get('type')
            
            if effect_type in ['DROP_SHADOW', 'INNER_SHADOW']:
                # Extract shadow properties
                offset_x = effect.get('offset', {}).get('x', 0)
                offset_y = effect.get('offset', {}).get('y', 0)
                blur = effect.get('radius', 0)
                spread = effect.get('spread', 0)
                color = ColorHandler.rgba_with_opacity(
                    effect.get('color', {}),
                    effect.get('color', {}).get('a', 1.0)
                )
                
                # Build shadow string
                inset = 'inset ' if effect_type == 'INNER_SHADOW' else ''
                shadow = f"{inset}{offset_x}px {offset_y}px {blur}px {spread}px {color}"
                shadows.append(shadow)
        
        return ', '.join(shadows) if shadows else ''
    
    @staticmethod
    def create_backdrop_effects(node: Dict) -> Dict[str, str]:
        """Handle backdrop blur and filters"""
        styles = {}
        
        if 'effects' in node:
            backdrop_filters = []
            
            for effect in node['effects']:
                if effect.get('type') == 'BACKGROUND_BLUR':
                    radius = effect.get('radius', 0)
                    backdrop_filters.append(f"blur({radius}px)")
            
            if backdrop_filters:
                styles['backdrop-filter'] = ' '.join(backdrop_filters)
                # Add webkit prefix for Safari
                styles['-webkit-backdrop-filter'] = styles['backdrop-filter']
                
                # Ensure backdrop is visible
                if 'fills' in node:
                    # Make background semi-transparent for backdrop effect
                    for fill in node['fills']:
                        if fill.get('type') == 'SOLID':
                            # Reduce opacity to show backdrop
                            fill['opacity'] = fill.get('opacity', 1.0) * 0.8
        
        return styles


class LayoutHandler:
    """Advanced layout handling for complex compositions"""
    
    @staticmethod
    def handle_auto_layout_wrap(node: Dict) -> Dict[str, str]:
        """Handle flex wrap and advanced auto layout"""
        styles = {}
        
        if node.get('layoutWrap') == 'WRAP':
            styles['flex-wrap'] = 'wrap'
            
            # Handle wrapped item spacing
            if 'itemSpacing' in node and 'counterAxisSpacing' in node:
                # CSS gap supports two values for row and column gap
                styles['gap'] = f"{node['counterAxisSpacing']}px {node['itemSpacing']}px"
        
        return styles
    
    @staticmethod
    def handle_layout_grids(node: Dict) -> Dict[str, str]:
        """Convert Figma layout grids to CSS Grid"""
        styles = {}
        
        if 'layoutGrids' in node:
            grids = node['layoutGrids']
            
            for grid in grids:
                if not grid.get('visible', True):
                    continue
                
                pattern = grid.get('pattern')
                
                if pattern == 'GRID':
                    size = grid.get('sectionSize', 10)
                    styles['display'] = 'grid'
                    styles['grid-template-columns'] = f"repeat(auto-fill, {size}px)"
                    styles['grid-template-rows'] = f"repeat(auto-fill, {size}px)"
                
                elif pattern == 'COLUMNS':
                    count = grid.get('count', 12)
                    gutter = grid.get('gutterSize', 20)
                    styles['display'] = 'grid'
                    styles['grid-template-columns'] = f"repeat({count}, 1fr)"
                    styles['gap'] = f"{gutter}px"
                
                elif pattern == 'ROWS':
                    count = grid.get('count', 1)
                    gutter = grid.get('gutterSize', 20)
                    styles['display'] = 'grid'
                    styles['grid-template-rows'] = f"repeat({count}, 1fr)"
                    styles['gap'] = f"{gutter}px"
        
        return styles


# Integration function to use all handlers
def apply_advanced_styles(node: Dict, base_styles: Dict) -> Dict:
    """Apply all advanced style handlers to a node"""
    styles = base_styles.copy()
    
    # Apply border handlers
    if 'strokes' in node:
        border_styles = AdvancedBorderHandler.handle_individual_borders(node)
        styles.update(border_styles)
        
        # Check for gradient borders
        gradient_border = AdvancedBorderHandler.handle_gradient_border(
            node['strokes'],
            node.get('strokeWeight', 1)
        )
        styles.update(gradient_border)
    
    # Apply gradient handlers
    if 'fills' in node:
        gradient_bg = GradientHandler.handle_multiple_gradients(node['fills'])
        if gradient_bg:
            styles['background'] = gradient_bg
    
    # Apply effect handlers
    if 'effects' in node:
        shadow = EffectsHandler.create_complex_shadow(node['effects'])
        if shadow:
            styles['box-shadow'] = shadow
        
        backdrop = EffectsHandler.create_backdrop_effects(node)
        styles.update(backdrop)
    
    # Apply layout handlers
    if 'layoutMode' in node:
        wrap_styles = LayoutHandler.handle_auto_layout_wrap(node)
        styles.update(wrap_styles)
    
    if 'layoutGrids' in node:
        grid_styles = LayoutHandler.handle_layout_grids(node)
        styles.update(grid_styles)
    
    return styles