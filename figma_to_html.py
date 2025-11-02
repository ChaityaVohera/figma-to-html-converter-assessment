"""
Figma to HTML/CSS Converter
A comprehensive system for converting Figma designs to pixel-perfect HTML/CSS
"""

import requests
import json
import os
import re
from typing import Dict, List, Any, Optional, Tuple
from dataclasses import dataclass
from pathlib import Path


@dataclass
class FigmaConfig:
    """Configuration for Figma API access"""
    api_token: str
    file_key: str
    base_url: str = "https://api.figma.com/v1"


class FigmaAPIClient:
    """Handles all Figma API interactions"""
    
    def __init__(self, config: FigmaConfig):
        self.config = config
        self.headers = {
            "X-Figma-Token": config.api_token
        }
    
    def get_file(self) -> Dict:
        """Fetch the complete Figma file data"""
        url = f"{self.config.base_url}/files/{self.config.file_key}"
        response = requests.get(url, headers=self.headers)
        response.raise_for_status()
        return response.json()
    
    def get_images(self, node_ids: List[str], format: str = "png", scale: int = 2) -> Dict:
        """Export images for specified nodes"""
        if not node_ids:
            return {}
        
        url = f"{self.config.base_url}/images/{self.config.file_key}"
        params = {
            "ids": ",".join(node_ids),
            "format": format,
            "scale": scale
        }
        response = requests.get(url, headers=self.headers, params=params)
        response.raise_for_status()
        return response.json()


class StyleExtractor:
    """Extracts and converts Figma styles to CSS"""
    
    @staticmethod
    def rgba_to_css(color: Dict[str, float], opacity: float = 1.0) -> str:
        """Convert Figma RGBA to CSS rgba()"""
        r = int(color.get('r', 0) * 255)
        g = int(color.get('g', 0) * 255)
        b = int(color.get('b', 0) * 255)
        a = color.get('a', 1.0) * opacity
        return f"rgba({r}, {g}, {b}, {a})"
    
    @staticmethod
    def extract_typography(node: Dict) -> Dict[str, str]:
        """Extract typography styles from a text node"""
        styles = {}
        
        if 'style' in node:
            style = node['style']
            
            # Font family and weight
            if 'fontFamily' in style:
                styles['font-family'] = f"'{style['fontFamily']}', sans-serif"
            if 'fontWeight' in style:
                styles['font-weight'] = str(style['fontWeight'])
            
            # Font size and line height
            if 'fontSize' in style:
                styles['font-size'] = f"{style['fontSize']}px"
            if 'lineHeightPx' in style:
                styles['line-height'] = f"{style['lineHeightPx']}px"
            elif 'lineHeightPercent' in style:
                styles['line-height'] = f"{style['lineHeightPercent']}%"
            
            # Text alignment
            if 'textAlignHorizontal' in style:
                align_map = {
                    'LEFT': 'left',
                    'CENTER': 'center',
                    'RIGHT': 'right',
                    'JUSTIFIED': 'justify'
                }
                styles['text-align'] = align_map.get(style['textAlignHorizontal'], 'left')
            
            # Letter spacing
            if 'letterSpacing' in style:
                styles['letter-spacing'] = f"{style['letterSpacing']}px"
            
            # Text decoration
            if 'textDecoration' in style:
                if style['textDecoration'] == 'UNDERLINE':
                    styles['text-decoration'] = 'underline'
                elif style['textDecoration'] == 'STRIKETHROUGH':
                    styles['text-decoration'] = 'line-through'
        
        return styles
    
    @staticmethod
    def extract_fills(fills: List[Dict], opacity: float = 1.0) -> Dict[str, str]:
        """Extract fill styles (solid colors, gradients, images)"""
        if not fills:
            return {}
        
        styles = {}
        backgrounds = []
        
        for fill in fills:
            if not fill.get('visible', True):
                continue
            
            fill_opacity = fill.get('opacity', 1.0) * opacity
            
            if fill['type'] == 'SOLID':
                color = StyleExtractor.rgba_to_css(fill['color'], fill_opacity)
                backgrounds.append(color)
            
            elif fill['type'] in ['GRADIENT_LINEAR', 'GRADIENT_RADIAL', 'GRADIENT_ANGULAR']:
                gradient = StyleExtractor.extract_gradient(fill, fill_opacity)
                if gradient:
                    backgrounds.append(gradient)
            
            elif fill['type'] == 'IMAGE':
                # Image fills need to be handled separately with exported images
                pass
        
        if backgrounds:
            if len(backgrounds) == 1:
                styles['background'] = backgrounds[0]
            else:
                # Multiple fills - layer them
                styles['background'] = ', '.join(reversed(backgrounds))
        
        return styles
    
    @staticmethod
    def extract_gradient(fill: Dict, opacity: float = 1.0) -> Optional[str]:
        """Convert Figma gradient to CSS gradient"""
        gradient_type = fill['type']
        gradient_stops = fill.get('gradientStops', [])
        
        if not gradient_stops:
            return None
        
        # Build color stops
        stops = []
        for stop in gradient_stops:
            color = StyleExtractor.rgba_to_css(stop['color'], opacity)
            position = stop['position'] * 100
            stops.append(f"{color} {position}%")
        
        stops_str = ', '.join(stops)
        
        if gradient_type == 'GRADIENT_LINEAR':
            # Calculate angle from gradient transform
            transform = fill.get('gradientTransform', [[1, 0, 0], [0, 1, 0]])
            angle = StyleExtractor.calculate_gradient_angle(transform)
            return f"linear-gradient({angle}deg, {stops_str})"
        
        elif gradient_type == 'GRADIENT_RADIAL':
            return f"radial-gradient(circle, {stops_str})"
        
        elif gradient_type == 'GRADIENT_ANGULAR':
            return f"conic-gradient({stops_str})"
        
        return None
    
    @staticmethod
    def calculate_gradient_angle(transform: List[List[float]]) -> float:
        """Calculate gradient angle from transform matrix"""
        import math
        # Simplified calculation - can be enhanced for accuracy
        return math.degrees(math.atan2(transform[0][1], transform[0][0]))
    
    @staticmethod
    def extract_strokes(strokes: List[Dict], weight: float = 1) -> Dict[str, str]:
        """Extract stroke/border styles"""
        if not strokes:
            return {}
        
        styles = {}
        borders = []
        
        for stroke in strokes:
            if not stroke.get('visible', True):
                continue
            
            if stroke['type'] == 'SOLID':
                color = StyleExtractor.rgba_to_css(stroke['color'], stroke.get('opacity', 1.0))
                borders.append(f"{weight}px solid {color}")
        
        if borders:
            # For multiple strokes, use the first one as border
            # Additional strokes could be handled with box-shadow
            styles['border'] = borders[0]
            
            if len(borders) > 1:
                # Use box-shadow for additional borders
                shadows = []
                for i, border in enumerate(borders[1:], 1):
                    # Parse border string and create inset shadow
                    parts = border.split(' ')
                    width = parts[0]
                    color = parts[2] if len(parts) > 2 else 'black'
                    shadows.append(f"inset 0 0 0 {width} {color}")
                styles['box-shadow'] = ', '.join(shadows)
        
        return styles
    
    @staticmethod
    def extract_effects(effects: List[Dict]) -> Dict[str, str]:
        """Extract effects (shadows, blurs)"""
        if not effects:
            return {}
        
        styles = {}
        shadows = []
        filters = []
        
        for effect in effects:
            if not effect.get('visible', True):
                continue
            
            if effect['type'] == 'DROP_SHADOW':
                shadow = StyleExtractor.extract_shadow(effect, False)
                if shadow:
                    shadows.append(shadow)
            
            elif effect['type'] == 'INNER_SHADOW':
                shadow = StyleExtractor.extract_shadow(effect, True)
                if shadow:
                    shadows.append(shadow)
            
            elif effect['type'] == 'LAYER_BLUR':
                radius = effect.get('radius', 0)
                filters.append(f"blur({radius}px)")
            
            elif effect['type'] == 'BACKGROUND_BLUR':
                radius = effect.get('radius', 0)
                styles['backdrop-filter'] = f"blur({radius}px)"
        
        if shadows:
            existing = styles.get('box-shadow', '')
            if existing:
                styles['box-shadow'] = f"{existing}, {', '.join(shadows)}"
            else:
                styles['box-shadow'] = ', '.join(shadows)
        
        if filters:
            styles['filter'] = ' '.join(filters)
        
        return styles
    
    @staticmethod
    def extract_shadow(effect: Dict, inset: bool = False) -> Optional[str]:
        """Convert Figma shadow to CSS box-shadow"""
        offset_x = effect.get('offset', {}).get('x', 0)
        offset_y = effect.get('offset', {}).get('y', 0)
        radius = effect.get('radius', 0)
        spread = effect.get('spread', 0)
        color = StyleExtractor.rgba_to_css(effect.get('color', {}))
        
        inset_str = 'inset ' if inset else ''
        return f"{inset_str}{offset_x}px {offset_y}px {radius}px {spread}px {color}"


class NodeConverter:
    """Converts Figma nodes to HTML/CSS"""
    
    def __init__(self):
        self.style_extractor = StyleExtractor()
        self.generated_classes = {}
        self.class_counter = 0
    
    def convert_node(self, node: Dict, parent_bounds: Dict = None, parent_has_auto_layout: bool = False) -> Tuple[str, str]:
        """Convert a Figma node to HTML and CSS"""
        node_type = node.get('type', '')
        
        # Generate unique class name
        class_name = self.generate_class_name(node)
        
        # Get node bounds for positioning calculations
        node_bounds = node.get('absoluteBoundingBox')
        
        # Check if current node has auto layout
        current_has_auto_layout = bool(node_type in ['FRAME', 'COMPONENT'] and node.get('layoutMode'))
        
        # Extract styles with relative positioning
        styles = self.extract_node_styles(node, parent_bounds, parent_has_auto_layout)
        
        # Generate HTML based on node type
        html = self.generate_html(node, class_name)
        
        # Generate CSS
        css = self.generate_css(class_name, styles)
        
        # Process children - sort by visual order (Y then X) only if NOT auto-layout
        if 'children' in node:
            child_html = []
            child_css = []
            
            visible_children = [child for child in node['children'] if child.get('visible', True)]
            
            if visible_children and not current_has_auto_layout:
                # Sort children by Y position (top to bottom), then X (left to right)
                def get_sort_key(child):
                    bounds = child.get('absoluteBoundingBox', {})
                    return (bounds.get('y', 0), bounds.get('x', 0))
                
                sorted_children = sorted(visible_children, key=get_sort_key)
            else:
                # Preserve original order for auto-layout (flex handles positioning)
                sorted_children = visible_children
            
            for child in sorted_children:
                # Pass current node's bounds as parent and auto layout info
                c_html, c_css = self.convert_node(child, node_bounds, current_has_auto_layout)
                child_html.append(c_html)
                child_css.append(c_css)
            
            # Insert children HTML
            if child_html:
                html = html.replace('</div>', ''.join(child_html) + '</div>')
            
            css += '\n'.join(child_css)
        
        return html, css
    
    def generate_class_name(self, node: Dict) -> str:
        """Generate a unique, descriptive class name"""
        name = node.get('name', 'element').lower()
        # Clean the name
        name = re.sub(r'[^a-z0-9]+', '-', name)
        name = name.strip('-')
        
        # Ensure uniqueness
        self.class_counter += 1
        return f"{name}-{self.class_counter}"
    
    def extract_node_styles(self, node: Dict, parent_bounds: Dict = None, parent_has_auto_layout: bool = False) -> Dict[str, str]:
        """Extract all styles from a node"""
        styles = {}
        node_type = node.get('type', '')
        is_container = node_type in ['FRAME', 'COMPONENT', 'INSTANCE', 'GROUP']
        
        # Position and dimensions
        if 'absoluteBoundingBox' in node:
            bounds = node['absoluteBoundingBox']
            styles['width'] = f"{bounds['width']}px"
            styles['height'] = f"{bounds['height']}px"
        
        # Layout properties - Auto layout (Flexbox) - check FIRST
        has_auto_layout = False
        if node_type in ['FRAME', 'COMPONENT'] and 'layoutMode' in node:
            has_auto_layout = True
            if node['layoutMode'] == 'HORIZONTAL':
                styles['display'] = 'flex'
                styles['flex-direction'] = 'row'
            elif node['layoutMode'] == 'VERTICAL':
                styles['display'] = 'flex'
                styles['flex-direction'] = 'column'
            
            # Alignment
            align_map = {
                'MIN': 'flex-start',
                'CENTER': 'center',
                'MAX': 'flex-end',
                'SPACE_BETWEEN': 'space-between'
            }
            
            if 'primaryAxisAlignItems' in node:
                styles['justify-content'] = align_map.get(node['primaryAxisAlignItems'], 'flex-start')
            if 'counterAxisAlignItems' in node:
                styles['align-items'] = align_map.get(node['counterAxisAlignItems'], 'flex-start')
            
            # Spacing
            if 'itemSpacing' in node:
                styles['gap'] = f"{node['itemSpacing']}px"
            
            # Padding
            if 'paddingTop' in node:
                padding = [
                    node.get('paddingTop', 0),
                    node.get('paddingRight', 0),
                    node.get('paddingBottom', 0),
                    node.get('paddingLeft', 0)
                ]
                styles['padding'] = ' '.join(f"{p}px" for p in padding)
        
        # Positioning logic - handle based on parent and current node state
        if parent_has_auto_layout:
            # Parent uses auto-layout: this element is positioned by flexbox
            # CRITICAL: Remove ALL absolute positioning properties - flex handles everything
            if 'left' in styles:
                del styles['left']
            if 'top' in styles:
                del styles['top']
            if 'right' in styles:
                del styles['right']
            if 'bottom' in styles:
                del styles['bottom']
            
            if has_auto_layout:
                # This node also has auto-layout - use relative for positioning context for its children
                styles['position'] = 'relative'
            else:
                # Child of flex container - use static positioning (flex handles it completely)
                styles['position'] = 'static'
        else:
            # Parent doesn't use auto-layout - need explicit positioning
            if 'absoluteBoundingBox' in node:
                bounds = node['absoluteBoundingBox']
                
                if parent_bounds is not None and isinstance(parent_bounds, dict) and 'x' in parent_bounds and 'y' in parent_bounds:
                    # Calculate position relative to parent
                    relative_x = bounds['x'] - parent_bounds['x']
                    relative_y = bounds['y'] - parent_bounds['y']
                    styles['left'] = f"{round(relative_x, 2)}px"
                    styles['top'] = f"{round(relative_y, 2)}px"
                    
                    # Always use absolute for explicit positioning when parent doesn't have auto-layout
                    # Even auto-layout containers need absolute positioning relative to parent
                    styles['position'] = 'absolute'
                else:
                    # Top-level element
                    styles['left'] = f"{bounds['x']}px"
                    styles['top'] = f"{bounds['y']}px"
                    styles['position'] = 'absolute'
        
        # Visual properties
        opacity = node.get('opacity', 1.0)
        if opacity < 1.0:
            styles['opacity'] = str(opacity)
        
        # Fills (background)
        if 'fills' in node:
            fill_styles = self.style_extractor.extract_fills(node['fills'], opacity)
            styles.update(fill_styles)
        
        # Strokes (borders)
        if 'strokes' in node:
            stroke_weight = node.get('strokeWeight', 1)
            stroke_styles = self.style_extractor.extract_strokes(node['strokes'], stroke_weight)
            styles.update(stroke_styles)
        
        # Individual stroke weights for each side
        if 'individualStrokeWeights' in node:
            weights = node['individualStrokeWeights']
            if weights.get('top', 0) != weights.get('right', 0) != weights.get('bottom', 0) != weights.get('left', 0):
                # Different weights per side
                styles['border-width'] = f"{weights.get('top', 0)}px {weights.get('right', 0)}px {weights.get('bottom', 0)}px {weights.get('left', 0)}px"
        
        # Corner radius
        if 'cornerRadius' in node and node['cornerRadius'] > 0:
            styles['border-radius'] = f"{node['cornerRadius']}px"
        elif 'rectangleCornerRadii' in node:
            radii = node['rectangleCornerRadii']
            styles['border-radius'] = ' '.join(f"{r}px" for r in radii)
        
        # Effects
        if 'effects' in node:
            effect_styles = self.style_extractor.extract_effects(node['effects'])
            styles.update(effect_styles)
        
        # Blend mode
        if 'blendMode' in node and node['blendMode'] != 'NORMAL':
            blend_map = {
                'MULTIPLY': 'multiply',
                'SCREEN': 'screen',
                'OVERLAY': 'overlay',
                'DARKEN': 'darken',
                'LIGHTEN': 'lighten',
                'COLOR_DODGE': 'color-dodge',
                'COLOR_BURN': 'color-burn',
                'HARD_LIGHT': 'hard-light',
                'SOFT_LIGHT': 'soft-light',
                'DIFFERENCE': 'difference',
                'EXCLUSION': 'exclusion',
                'HUE': 'hue',
                'SATURATION': 'saturation',
                'COLOR': 'color',
                'LUMINOSITY': 'luminosity'
            }
            if node['blendMode'] in blend_map:
                styles['mix-blend-mode'] = blend_map[node['blendMode']]
        
        # Text-specific styles
        if node.get('type') == 'TEXT':
            text_styles = self.style_extractor.extract_typography(node)
            styles.update(text_styles)
            
            # Text color - remove background from text nodes
            if 'fills' in node and node['fills']:
                for fill in node['fills']:
                    if fill.get('type') == 'SOLID' and fill.get('visible', True):
                        styles['color'] = self.style_extractor.rgba_to_css(fill['color'])
                        # Remove background from text nodes - only use color
                        if 'background' in styles:
                            del styles['background']
                        break
        
        # Constraints (for absolute positioning) - only if not already positioned AND not in auto-layout
        if 'constraints' in node and 'left' not in styles and 'top' not in styles and not parent_has_auto_layout:
            constraints = node['constraints']
            parent_relative = False
            
            if constraints.get('horizontal') == 'CENTER':
                styles['left'] = '50%'
                styles['transform'] = 'translateX(-50%)'
                parent_relative = True
            elif constraints.get('horizontal') == 'RIGHT':
                styles['right'] = '0'
                parent_relative = True
            elif constraints.get('horizontal') == 'LEFT':
                styles['left'] = '0'
                parent_relative = True
            
            if constraints.get('vertical') == 'CENTER':
                styles['top'] = '50%'
                existing_transform = styles.get('transform', '')
                if existing_transform:
                    styles['transform'] = f"{existing_transform} translateY(-50%)"
                else:
                    styles['transform'] = 'translateY(-50%)'
                parent_relative = True
            elif constraints.get('vertical') == 'BOTTOM':
                styles['bottom'] = '0'
                parent_relative = True
            elif constraints.get('vertical') == 'TOP':
                styles['top'] = '0'
                parent_relative = True
            
            if parent_relative and 'position' not in styles:
                styles['position'] = 'absolute'
        
        return styles
    
    def generate_html(self, node: Dict, class_name: str) -> str:
        """Generate HTML for a node"""
        node_type = node.get('type', '')
        
        if node_type == 'TEXT':
            # Text node
            text = node.get('characters', '')
            return f'<div class="{class_name}">{text}</div>'
        
        elif node_type == 'RECTANGLE' or node_type == 'ELLIPSE':
            # Shape nodes
            return f'<div class="{class_name}"></div>'
        
        elif node_type == 'VECTOR':
            # Vector/SVG node - would need special handling
            return f'<div class="{class_name}"><!-- Vector shape --></div>'
        
        elif node_type in ['FRAME', 'COMPONENT', 'INSTANCE', 'GROUP']:
            # Container nodes
            return f'<div class="{class_name}"></div>'
        
        else:
            # Default container
            return f'<div class="{class_name}"></div>'
    
    def generate_css(self, class_name: str, styles: Dict[str, str]) -> str:
        """Generate CSS rules for a class"""
        if not styles:
            return ''
        
        css_rules = []
        for prop, value in styles.items():
            css_rules.append(f"  {prop}: {value};")
        
        return f".{class_name} {{\n" + '\n'.join(css_rules) + "\n}\n"


class FigmaToHTMLConverter:
    """Main converter orchestrator"""
    
    def __init__(self, config: FigmaConfig):
        self.client = FigmaAPIClient(config)
        self.converter = NodeConverter()
        self.output_dir = Path("output")
        self.output_dir.mkdir(exist_ok=True)
    
    def convert(self, output_name: str = "index"):
        """Convert Figma file to HTML/CSS"""
        print("Fetching Figma file...")
        file_data = self.client.get_file()
        
        print("Processing document structure...")
        document = file_data['document']
        
        # Find all pages (can be PAGE or CANVAS type)
        pages = []
        for child in document.get('children', []):
            if child.get('type') == 'PAGE':
                pages.append(child)
            elif child.get('type') == 'CANVAS':
                # CANVAS nodes are pages in newer Figma format
                pages.append(child)
        
        if not pages:
            print("⚠️ Warning: No pages found in the Figma file!")
            all_html = []
            all_css = []
        else:
            all_html = []
            all_css = []
            
            for page in pages:
                print(f"Converting page: {page.get('name', 'Unnamed')}")
                
                # Convert each top-level frame in the page
                page_children = page.get('children', [])
                if not page_children:
                    print(f"  ⚠️ Page '{page.get('name')}' has no children")
                else:
                    for frame in page_children:
                        if frame.get('visible', True):
                            html, css = self.converter.convert_node(frame, None, False)
                            all_html.append(f'<!-- {frame.get("name", "Frame")} -->\n{html}')
                            all_css.append(css)
        
        # Generate final HTML file
        self.generate_output_files(output_name, all_html, all_css)
        
        print(f"Conversion complete! Files saved in {self.output_dir}")
    
    def generate_output_files(self, name: str, html_parts: List[str], css_parts: List[str]):
        """Generate the final HTML and CSS files"""
        
        # CSS file
        css_content = """/* Figma to CSS - Generated Styles */

* {
  margin: 0;
  padding: 0;
  box-sizing: border-box;
}

body {
  font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Oxygen, Ubuntu, Cantarell, sans-serif;
  line-height: 1.5;
  -webkit-font-smoothing: antialiased;
  -moz-osx-font-smoothing: grayscale;
}

.container {
  position: relative;
  width: 100%;
  min-height: 100vh;
}

""" + '\n'.join(css_parts)
        
        css_path = self.output_dir / f"{name}.css"
        with open(css_path, 'w', encoding='utf-8') as f:
            f.write(css_content)
        
        # HTML file
        html_content = f"""<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Figma Design - {name}</title>
    <link rel="stylesheet" href="{name}.css">
</head>
<body>
    <div class="container">
        {''.join(html_parts)}
    </div>
</body>
</html>"""
        
        html_path = self.output_dir / f"{name}.html"
        with open(html_path, 'w', encoding='utf-8') as f:
            f.write(html_content)
        
        print(f"Generated: {html_path}")
        print(f"Generated: {css_path}")


def main():
    """Main entry point"""
    # Configuration
    # You need to set these values:
    API_TOKEN = os.environ.get('FIGMA_API_TOKEN', 'your-figma-api-token-here')
    FILE_KEY = os.environ.get('FIGMA_FILE_KEY', 'your-figma-file-key-here')
    
    if API_TOKEN == 'your-figma-api-token-here':
        print("Please set your Figma API token in the FIGMA_API_TOKEN environment variable")
        print("You can get it from: https://www.figma.com/developers/api#access-tokens")
        return
    
    if FILE_KEY == 'your-figma-file-key-here':
        print("Please set your Figma file key in the FIGMA_FILE_KEY environment variable")
        print("The file key is the part after /file/ in your Figma URL")
        print("Example: https://www.figma.com/file/ABC123/Design -> ABC123")
        return
    
    # Create configuration
    config = FigmaConfig(
        api_token=API_TOKEN,
        file_key=FILE_KEY
    )
    
    # Run converter
    converter = FigmaToHTMLConverter(config)
    converter.convert("figma-design")


if __name__ == "__main__":
    main()