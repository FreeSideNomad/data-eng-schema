# PDF Generation Guide

Generate a professionally formatted PDF from the data engineering guide with automatic table of contents and index.

## Quick Start

```bash
# First, check if all dependencies are installed
./scripts/check-dependencies.sh

# Then generate the PDF
./generate-pdf.sh
```

The script will:
1. Check all required dependencies
2. Set up a Python virtual environment
3. Install Python packages
4. Preprocess the markdown
5. Generate LaTeX with custom styling
6. Compile to PDF with TOC and index

## Requirements

### macOS (using MacPorts)

```bash
# Check if pandoc is already installed
which pandoc

# Check if LaTeX is already installed
which pdflatex

# If not installed, install MacPorts first (if not already installed)
# Download from: https://www.macports.org/install.php
# Or check if already installed:
which port

# Install pandoc (if not already installed)
sudo port install pandoc

# Install LaTeX (choose one)
sudo port install texlive                    # Minimal (~500MB) - recommended
# or
sudo port install texlive-latex-extra \
                  texlive-fonts-extra        # More complete (~1.5GB)

# Python 3.8+ should already be installed on macOS
# Verify:
python3 --version
```

### Linux (Ubuntu/Debian)

```bash
# Install dependencies
sudo apt-get update
sudo apt-get install -y \
    python3 \
    python3-venv \
    python3-pip \
    pandoc \
    texlive-full

# Or minimal LaTeX install (faster)
sudo apt-get install -y \
    texlive-latex-base \
    texlive-latex-recommended \
    texlive-latex-extra \
    texlive-fonts-recommended \
    texlive-fonts-extra
```

## What Gets Generated

### Output

- **File**: `output/data-engineering-guide.pdf`
- **Pages**: ~300-400 pages (estimated)
- **Size**: 5-10 MB (estimated)

### Features

✓ **Title Page** - Professional cover with metadata
✓ **Table of Contents** - Clickable with 2-level depth
✓ **13 Chapters** - All content from markdown
✓ **Syntax Highlighting** - Color-coded Python, SQL, YAML, Bash
✓ **Index** - Alphabetical index of patterns and key terms
✓ **Hyperlinks** - Clickable cross-references and URLs
✓ **Professional Fonts** - Libertine for text, DejaVu for code
✓ **Page Numbers** - Headers with chapter/section names

## Project Structure

```
.
├── generate-pdf.sh                    # Main generation script
├── guide-to-data-engineering.md       # Source markdown
├── scripts/
│   ├── requirements.txt               # Python dependencies
│   ├── preprocess-markdown.py         # Markdown preprocessing
│   ├── create-latex-header.py         # LaTeX styling
│   └── postprocess-tex.py             # LaTeX post-processing
├── build/                             # Temporary build files (can delete)
│   ├── guide-preprocessed.md
│   ├── header.tex
│   ├── guide.tex
│   ├── guide-final.tex
│   └── guide-final.pdf
└── output/
    └── data-engineering-guide.pdf     # Final output
```

## Customization

### Modify Fonts

Edit `scripts/create-latex-header.py`:

```python
# Change fonts (around line 20)
\usepackage{libertine}           # Body text
\usepackage[scaled=0.9]{DejaVuSansMono}  # Code
```

Popular alternatives:
- `\usepackage{palatino}` - Palatino font
- `\usepackage{charter}` - Charter font
- `\usepackage{lmodern}` - Latin Modern

### Modify Page Size

Edit `scripts/create-latex-header.py`:

```python
# Change geometry (around line 10)
\usepackage[
    paperwidth=8.5in,    # US Letter width
    paperheight=11in,    # US Letter height
    margin=1in           # Margins
]{geometry}

# For A4:
# paperwidth=210mm, paperheight=297mm
```

### Modify Code Highlighting

Edit `scripts/create-latex-header.py`:

```python
# Change color scheme (around line 50)
\lstset{
    backgroundcolor=\color{codegray},
    ...
}
```

### Add Custom Index Entries

Edit `scripts/preprocess-markdown.py`:

```python
# Add more key terms (around line 40)
key_terms = [
    'your-term-here',
    ...
]
```

## Troubleshooting

### "pandoc: command not found"

**Check first**:
```bash
which pandoc
```

**Solution**: Install pandoc
```bash
# macOS with MacPorts
sudo port install pandoc

# Linux
sudo apt-get install pandoc
```

### "pdflatex: command not found"

**Check first**:
```bash
which pdflatex
```

**Solution**: Install LaTeX distribution
```bash
# macOS with MacPorts
sudo port install texlive

# Linux
sudo apt-get install texlive-latex-base
```

### LaTeX Compilation Errors

**Check logs**:
```bash
cat build/pdflatex-pass1.log | tail -100
```

**Common issues**:

1. **Missing LaTeX packages**
   ```bash
   # macOS with MacPorts - install additional packages
   sudo port install texlive-latex-extra texlive-fonts-extra

   # Linux - install full texlive
   sudo apt-get install texlive-full
   ```

2. **Special characters in markdown**
   - Check for unescaped LaTeX special chars: `& % $ # _ { } ~ ^`
   - The preprocessor should handle most cases

3. **Long lines in code blocks**
   - Lines longer than page width will be wrapped automatically
   - Adjust font size in `create-latex-header.py` if needed

### "Module not found" Python Errors

**Solution**: Ensure virtual environment is activated
```bash
source .venv/bin/activate
pip install -r scripts/requirements.txt
```

### PDF is Too Large

**Solutions**:

1. **Compress images** (if any are added later):
   ```bash
   gs -sDEVICE=pdfwrite -dCompatibilityLevel=1.4 \
      -dPDFSETTINGS=/ebook -dNOPAUSE -dQUIET -dBATCH \
      -sOutputFile=output-compressed.pdf input.pdf
   ```

2. **Reduce code font size** in `create-latex-header.py`:
   ```python
   basicstyle=\tiny\ttfamily,  # Smaller code font
   ```

## Advanced Usage

### Generate Without Cleanup

```bash
# Keep build artifacts for debugging
./generate-pdf.sh
# Answer 'N' when asked to clean up
```

### Manual Steps

```bash
# 1. Set up environment
python3 -m venv .venv
source .venv/bin/activate
pip install -r scripts/requirements.txt

# 2. Preprocess
python3 scripts/preprocess-markdown.py \
    guide-to-data-engineering.md \
    build/guide-preprocessed.md

# 3. Generate LaTeX header
python3 scripts/create-latex-header.py build/header.tex

# 4. Convert with pandoc
pandoc build/guide-preprocessed.md \
    -o build/guide.tex \
    --from=markdown --to=latex --standalone \
    --toc --toc-depth=2 --number-sections \
    --include-in-header=build/header.tex

# 5. Post-process
python3 scripts/postprocess-tex.py \
    build/guide.tex \
    build/guide-final.tex

# 6. Compile (3 passes for TOC and index)
cd build
pdflatex guide-final.tex
makeindex guide-final.idx
pdflatex guide-final.tex
pdflatex guide-final.tex
```

### Customize Preprocessing

Edit `scripts/preprocess-markdown.py` to:
- Add more index entries
- Change page break locations
- Modify code block language detection
- Adjust title page format

### Customize LaTeX Styling

Edit `scripts/create-latex-header.py` to:
- Change fonts and colors
- Adjust margins and spacing
- Modify header/footer layout
- Add custom LaTeX packages

## Performance

Typical generation time:
- Preprocessing: ~5 seconds
- Pandoc conversion: ~30 seconds
- LaTeX compilation (3 passes): ~2-4 minutes
- **Total**: ~3-5 minutes

The LaTeX compilation is the slowest step due to:
- Syntax highlighting for code blocks
- Index generation
- Cross-reference resolution

## Output Quality

The generated PDF includes:

- **High-quality typography** with professional fonts
- **Syntax-highlighted code** in 4+ languages
- **Clickable links** for navigation and external references
- **Searchable text** including code blocks
- **Print-ready formatting** suitable for professional distribution

## Contributing

To improve the PDF generation:

1. **Fonts**: Add better font options in `create-latex-header.py`
2. **Styling**: Enhance visual design in LaTeX header
3. **Index**: Add more auto-indexed terms in `preprocess-markdown.py`
4. **Performance**: Optimize LaTeX compilation settings
5. **Documentation**: Improve this guide based on user feedback

## License

Same license as the main taxonomy project.

## Support

For issues with PDF generation:

1. Check this README troubleshooting section
2. Review log files in `build/` directory
3. Report issues with log excerpts and system info
4. Include pandoc and LaTeX version numbers
