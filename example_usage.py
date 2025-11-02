"""
Example usage of the Figma to HTML/CSS converter
Run this after setting up your environment variables
"""

import os
from pathlib import Path
from dotenv import load_dotenv
from figma_to_html import FigmaConfig, FigmaToHTMLConverter, NodeConverter
from edge_case_handlers import apply_advanced_styles

# Load environment variables from .env file
load_dotenv()


def enhanced_converter_example():
    """
    Example showing how to use the converter with advanced edge case handling
    """
    
    # Get credentials from environment or .env file
    api_token = os.getenv('FIGMA_API_TOKEN')
    file_key = os.getenv('FIGMA_FILE_KEY')
    
    if not api_token or not file_key:
        print("Error: Please set FIGMA_API_TOKEN and FIGMA_FILE_KEY in .env file")
        print("\nExample .env file:")
        print("FIGMA_API_TOKEN=your-token-here")
        print("FIGMA_FILE_KEY=your-file-key-here")
        return
    
    # Create enhanced converter with edge case handling
    class EnhancedNodeConverter(NodeConverter):
        """Extended converter with advanced style handling"""
        
        def extract_node_styles(self, node, parent_bounds=None, parent_has_auto_layout=False):
            # Get base styles
            styles = super().extract_node_styles(node, parent_bounds, parent_has_auto_layout)
            
            # Apply advanced handlers for tricky cases
            styles = apply_advanced_styles(node, styles)
            
            return styles
    
    # Create configuration
    config = FigmaConfig(
        api_token=api_token,
        file_key=file_key
    )
    
    # Initialize converter with enhanced node converter
    converter = FigmaToHTMLConverter(config)
    converter.converter = EnhancedNodeConverter()
    
    try:
        # Run conversion
        print("Starting Figma to HTML/CSS conversion...")
        print(f"File key: {file_key}")
        print("-" * 50)
        
        converter.convert("figma-design")
        
        print("-" * 50)
        print("✅ Conversion completed successfully!")
        print("\nOutput files:")
        print("  • output/figma-design.html")
        print("  • output/figma-design.css")
        print("\nOpen output/figma-design.html in a browser to view the result.")
        
    except Exception as e:
        print(f"❌ Error during conversion: {e}")
        print("\nTroubleshooting:")
        print("1. Verify your API token is valid")
        print("2. Check that you have access to the Figma file")
        print("3. Ensure the file key is correct")
        print("4. Check your internet connection")


def batch_conversion_example():
    """
    Example for converting multiple Figma files
    """
    
    # List of files to convert
    files_to_convert = [
        {'key': 'file-key-1', 'name': 'landing-page'},
        {'key': 'file-key-2', 'name': 'dashboard'},
        {'key': 'file-key-3', 'name': 'components'},
    ]
    
    api_token = os.getenv('FIGMA_API_TOKEN')
    
    for file_info in files_to_convert:
        print(f"\nConverting: {file_info['name']}")
        
        config = FigmaConfig(
            api_token=api_token,
            file_key=file_info['key']
        )
        
        converter = FigmaToHTMLConverter(config)
        
        try:
            converter.convert(file_info['name'])
            print(f"✅ {file_info['name']} converted successfully")
        except Exception as e:
            print(f"❌ Failed to convert {file_info['name']}: {e}")


def validate_output():
    """
    Simple validation to check if output files are generated correctly
    """
    output_dir = Path("output")
    
    if not output_dir.exists():
        print("Output directory doesn't exist")
        return False
    
    html_file = output_dir / "figma-design.html"
    css_file = output_dir / "figma-design.css"
    
    # Check if files exist and have content
    checks = []
    
    if html_file.exists():
        size = html_file.stat().st_size
        checks.append(f"✅ HTML file exists ({size} bytes)")
    else:
        checks.append("❌ HTML file missing")
    
    if css_file.exists():
        size = css_file.stat().st_size
        checks.append(f"✅ CSS file exists ({size} bytes)")
        
        # Check for some expected CSS patterns
        css_content = css_file.read_text()
        
        if "display: flex" in css_content:
            checks.append("✅ Flexbox layouts detected")
        
        if "gradient" in css_content:
            checks.append("✅ Gradients detected")
        
        if "box-shadow" in css_content:
            checks.append("✅ Shadows detected")
        
        if "border-radius" in css_content:
            checks.append("✅ Rounded corners detected")
            
    else:
        checks.append("❌ CSS file missing")
    
    print("\nValidation Results:")
    for check in checks:
        print(f"  {check}")
    
    return all("✅" in check for check in checks[:2])  # At least files exist


if __name__ == "__main__":
    # Run the enhanced converter
    enhanced_converter_example()
    
    # Validate output
    print("\n" + "=" * 50)
    if validate_output():
        print("\n🎉 All validations passed! Your HTML/CSS is ready.")
    else:
        print("\n⚠️ Some validations failed. Please check the output.")
    
    # Uncomment to run batch conversion
    # batch_conversion_example()