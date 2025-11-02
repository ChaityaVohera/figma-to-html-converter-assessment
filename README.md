# Figma to HTML/CSS Converter

A comprehensive system that converts Figma designs to pixel-perfect HTML/CSS using the Figma REST API.

## Features

- **Complete Style Extraction**: Handles colors, gradients, shadows, borders, and effects
- **Layout Support**: Converts Auto Layout to Flexbox, handles absolute positioning and constraints
- **Typography**: Preserves fonts, sizes, weights, line heights, and text alignment
- **Advanced Styling**: Supports blend modes, backdrop filters, and complex border radius
- **Multi-layer Support**: Handles multiple fills, strokes, and shadows
- **Responsive Structure**: Generates clean, semantic HTML with organized CSS

## Setup

### 1. Get Your Figma API Token

1. Log in to Figma
2. Go to Settings → Account → Personal access tokens
3. Create a new token and copy it

### 2. Copy the Figma File

1. Open the provided Figma file
2. Duplicate it to your workspace (File → Duplicate to your drafts)
3. Copy the file key from the URL: `https://www.figma.com/file/[FILE_KEY]/[FILE_NAME]`

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure Environment

Create a `.env` file or set environment variables:

```bash
export FIGMA_API_TOKEN="your-token-here"
export FIGMA_FILE_KEY="your-file-key-here"
```

## Quick Start

1. **Install dependencies:**
   ```bash
   ./setup.sh
   ```

2. **Configure environment:**
   ```bash
   cp .env.example .env
   # Edit .env and add your FIGMA_API_TOKEN and FIGMA_FILE_KEY
   ```

3. **Run the converter:**
   ```bash
   ./run.sh
   ```
   
   Or manually:
   ```bash
   source venv/bin/activate
   python example_usage.py
   ```

This will:

1. Fetch the Figma file data via API
2. Parse the document structure
3. Convert each frame to HTML/CSS
4. Generate output files in the `output/` directory

## Output Structure

```
output/
├── figma-design.html  # Main HTML file
└── figma-design.css   # Compiled CSS styles
```

## How It Works

### 1. **FigmaAPIClient**

- Fetches file data from Figma API
- Handles authentication and API calls
- Can export images for image fills (enhancement)

### 2. **StyleExtractor**

- Converts Figma color formats to CSS rgba()
- Transforms gradients (linear, radial, conic)
- Processes effects (shadows, blurs)
- Handles typography properties
- Manages complex borders and strokes

### 3. **NodeConverter**

- Recursively processes Figma node tree
- Generates unique class names
- Extracts all style properties
- Creates semantic HTML structure
- Handles different node types (frames, text, shapes)

### 4. **Layout Handling**

- Auto Layout → CSS Flexbox
- Constraints → Absolute positioning
- Spacing → Gap and padding
- Alignment → Justify-content and align-items

## Supported Figma Features

### ✅ Fully Supported

- Frames and Groups
- Text with all typography properties
- Solid fills and colors
- Linear, radial, and angular gradients
- Borders with individual side weights
- Drop shadows and inner shadows
- Border radius (uniform and individual corners)
- Opacity and blend modes
- Auto Layout (Flexbox)
- Padding and spacing

### ⚡ Partially Supported

- Vector shapes (converted to divs)
- Image fills (requires additional image export)
- Complex gradient transforms
- Background blur (CSS backdrop-filter)
- Some advanced blend modes

### 🔄 In Progress

- Components and instances
- Variants and interactions
- Vector/SVG path data
- Image optimization and embedding
- Responsive breakpoints

## Known Limitations

1. **Vector Graphics**: Vector shapes are currently rendered as empty divs. Full SVG path extraction would require additional parsing of vector data.

2. **Images**: Image fills need separate API calls to export. The current implementation marks where images should go but doesn't fetch them automatically.

3. **Fonts**: Custom fonts need to be imported separately. The system uses fallback fonts if the exact font isn't available.

4. **Interactions**: Figma interactions, animations, and prototyping features are not converted.

5. **Complex Transforms**: Some complex transformations and rotations may not be perfectly replicated.

6. **Text Styles**: Rich text with multiple styles within a single text node requires additional parsing.

## Extending the System

### Adding Image Support

```python
# In FigmaAPIClient.get_images()
node_ids = collect_image_nodes(document)
images = self.get_images(node_ids)
# Download and embed images
```

### Supporting SVG Vectors

```python
# In NodeConverter.generate_html()
if node_type == 'VECTOR':
    svg_path = extract_vector_path(node)
    return f'<svg>...</svg>'
```

### Adding Component Support

```python
# Track component definitions
components = {}
if node['type'] == 'COMPONENT':
    components[node['id']] = node
# Reuse for instances
```

## Performance Optimizations

1. **CSS Deduplication**: Identify and merge duplicate styles
2. **Class Optimization**: Group elements with identical styles
3. **Image Lazy Loading**: Add loading="lazy" for images
4. **Critical CSS**: Extract above-the-fold styles

## Testing

Test the converter with various Figma designs:

- Simple layouts (cards, buttons)
- Complex gradients and shadows
- Auto Layout compositions
- Text-heavy designs
- Mixed blend modes

## Contributing

Areas for contribution:

1. SVG path extraction
2. Image optimization pipeline
3. CSS animation from Figma prototypes
4. Component library generation
5. Tailwind/Bootstrap class mapping

## License

MIT

## Support

For issues or questions:

- Check the [Known Limitations](#known-limitations) section
- Review generated HTML/CSS for specific problems
- Ensure Figma API token has proper permissions
