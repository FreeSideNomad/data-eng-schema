#!/bin/bash
#
# Generate PDF from guide-to-data-engineering.md
#
# This script:
# 1. Sets up Python virtual environment
# 2. Preprocesses markdown (adds index entries, improves formatting)
# 3. Generates LaTeX header with custom styling
# 4. Converts markdown to LaTeX using pandoc
# 5. Post-processes LaTeX (adds index, TOC improvements)
# 6. Compiles to PDF using pdflatex (twice for TOC and index)
#
# Requirements:
#   - Python 3.8+
#   - pandoc (install: brew install pandoc on macOS)
#   - LaTeX distribution (install: brew install --cask mactex-no-gui)
#

set -e  # Exit on error

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Configuration
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_ROOT="$(cd "$SCRIPT_DIR" && pwd)"
SCRIPTS_DIR="$PROJECT_ROOT/scripts"
BUILD_DIR="$PROJECT_ROOT/build"
OUTPUT_DIR="$PROJECT_ROOT/output"

INPUT_MD="$PROJECT_ROOT/guide-to-data-engineering.md"
OUTPUT_PDF="$OUTPUT_DIR/data-engineering-guide.pdf"

VENV_DIR="$PROJECT_ROOT/.venv"

# Function to print colored messages
print_step() {
    echo -e "${BLUE}==>${NC} ${GREEN}$1${NC}"
}

print_error() {
    echo -e "${RED}ERROR:${NC} $1"
}

print_warning() {
    echo -e "${YELLOW}WARNING:${NC} $1"
}

# Check if running on macOS or Linux
if [[ "$OSTYPE" == "darwin"* ]]; then
    OS="macos"
elif [[ "$OSTYPE" == "linux-gnu"* ]]; then
    OS="linux"
else
    print_error "Unsupported OS: $OSTYPE"
    exit 1
fi

print_step "Data Engineering Guide - PDF Generator"
echo ""

# Check dependencies
print_step "Checking dependencies..."

# Check Python
if ! command -v python3 &> /dev/null; then
    print_error "Python 3 is not installed"
    exit 1
fi
PYTHON_VERSION=$(python3 --version | awk '{print $2}')
echo "  ✓ Python $PYTHON_VERSION"

# Check pandoc
if ! command -v pandoc &> /dev/null; then
    print_error "pandoc is not installed"
    echo ""
    echo "Install pandoc:"
    if [[ "$OS" == "macos" ]]; then
        # Check if MacPorts is installed
        if command -v port &> /dev/null; then
            echo "  sudo port install pandoc"
        else
            echo "  MacPorts not found. Install MacPorts first from:"
            echo "  https://www.macports.org/install.php"
            echo ""
            echo "  Then run: sudo port install pandoc"
        fi
    else
        echo "  sudo apt-get install pandoc"
    fi
    exit 1
fi
PANDOC_VERSION=$(pandoc --version | head -1 | awk '{print $2}')
echo "  ✓ pandoc $PANDOC_VERSION"

# Check pdflatex
if ! command -v pdflatex &> /dev/null; then
    print_error "pdflatex is not installed (LaTeX distribution required)"
    echo ""
    echo "Install LaTeX:"
    if [[ "$OS" == "macos" ]]; then
        # Check if MacPorts is installed
        if command -v port &> /dev/null; then
            echo "  sudo port install texlive           # Minimal (~500MB)"
            echo "  # or"
            echo "  sudo port install texlive-latex-extra texlive-fonts-extra  # More complete"
        else
            echo "  MacPorts not found. Install MacPorts first from:"
            echo "  https://www.macports.org/install.php"
            echo ""
            echo "  Then run: sudo port install texlive"
        fi
    else
        echo "  sudo apt-get install texlive-full"
    fi
    exit 1
fi
LATEX_VERSION=$(pdflatex --version | head -1)
echo "  ✓ LaTeX ($LATEX_VERSION)"

# Check makeindex
if ! command -v makeindex &> /dev/null; then
    print_warning "makeindex not found - index generation may fail"
else
    echo "  ✓ makeindex"
fi

echo ""

# Create directories
print_step "Setting up directories..."
mkdir -p "$BUILD_DIR"
mkdir -p "$OUTPUT_DIR"
mkdir -p "$SCRIPTS_DIR"
echo "  ✓ Build directory: $BUILD_DIR"
echo "  ✓ Output directory: $OUTPUT_DIR"
echo ""

# Set up virtual environment
print_step "Setting up Python virtual environment..."
if [ ! -d "$VENV_DIR" ]; then
    python3 -m venv "$VENV_DIR"
    echo "  ✓ Created virtual environment"
else
    echo "  ✓ Using existing virtual environment"
fi

# Activate virtual environment
source "$VENV_DIR/bin/activate"
echo "  ✓ Activated virtual environment"
echo ""

# Install Python dependencies
print_step "Installing Python dependencies..."
pip install --quiet --upgrade pip
pip install --quiet -r "$SCRIPTS_DIR/requirements.txt"
echo "  ✓ Installed Python packages"
echo ""

# Make scripts executable
chmod +x "$SCRIPTS_DIR"/*.py

# Step 1: Preprocess markdown
print_step "Step 1/6: Preprocessing markdown..."
PREPROCESSED_MD="$BUILD_DIR/guide-preprocessed.md"
python3 "$SCRIPTS_DIR/preprocess-markdown.py" "$INPUT_MD" "$PREPROCESSED_MD"
echo ""

# Step 2: Create LaTeX header
print_step "Step 2/6: Creating LaTeX header..."
LATEX_HEADER="$BUILD_DIR/header.tex"
python3 "$SCRIPTS_DIR/create-latex-header.py" "$LATEX_HEADER"
echo ""

# Step 3: Convert markdown to LaTeX
print_step "Step 3/6: Converting markdown to LaTeX (this may take a minute)..."
LATEX_FILE="$BUILD_DIR/guide.tex"

pandoc \
    "$PREPROCESSED_MD" \
    -o "$LATEX_FILE" \
    --from=markdown \
    --to=latex \
    --standalone \
    --toc \
    --toc-depth=2 \
    --number-sections \
    --highlight-style=tango \
    --include-in-header="$LATEX_HEADER" \
    --variable documentclass=book \
    --variable classoption=11pt \
    --variable classoption=openany \
    --variable geometry:margin=1in \
    --variable fontsize=11pt \
    --variable urlcolor=blue \
    --variable linkcolor=blue \
    --variable lang=en-US \
    --filter pandoc-crossref 2>/dev/null || \
pandoc \
    "$PREPROCESSED_MD" \
    -o "$LATEX_FILE" \
    --from=markdown \
    --to=latex \
    --standalone \
    --toc \
    --toc-depth=2 \
    --number-sections \
    --highlight-style=tango \
    --include-in-header="$LATEX_HEADER" \
    --variable documentclass=book \
    --variable classoption=11pt \
    --variable classoption=openany \
    --variable geometry:margin=1in \
    --variable fontsize=11pt \
    --variable urlcolor=blue \
    --variable linkcolor=blue \
    --variable lang=en-US

echo "  ✓ Converted to LaTeX"
echo ""

# Step 4: Post-process LaTeX
print_step "Step 4/6: Post-processing LaTeX..."
FINAL_LATEX="$BUILD_DIR/guide-final.tex"
python3 "$SCRIPTS_DIR/postprocess-tex.py" "$LATEX_FILE" "$FINAL_LATEX"
echo ""

# Step 5: Compile PDF (first pass)
print_step "Step 5/6: Compiling PDF (pass 1/3 - generating TOC)..."
cd "$BUILD_DIR"
pdflatex -interaction=nonstopmode -halt-on-error "guide-final.tex" > pdflatex-pass1.log 2>&1 || {
    print_error "First LaTeX compilation failed"
    echo "Check log file: $BUILD_DIR/pdflatex-pass1.log"
    tail -50 pdflatex-pass1.log
    exit 1
}
echo "  ✓ First pass complete"
echo ""

# Step 6: Generate index
print_step "Step 6/6: Generating index and final compilation..."
if command -v makeindex &> /dev/null; then
    makeindex "guide-final.idx" > makeindex.log 2>&1 || {
        print_warning "Index generation had warnings (continuing)"
    }
    echo "  ✓ Index generated"
fi

# Second pass - resolve references
print_step "Compiling PDF (pass 2/3 - resolving references)..."
pdflatex -interaction=nonstopmode -halt-on-error "guide-final.tex" > pdflatex-pass2.log 2>&1 || {
    print_error "Second LaTeX compilation failed"
    echo "Check log file: $BUILD_DIR/pdflatex-pass2.log"
    tail -50 pdflatex-pass2.log
    exit 1
}
echo "  ✓ Second pass complete"

# Third pass - finalize
print_step "Compiling PDF (pass 3/3 - finalizing)..."
pdflatex -interaction=nonstopmode -halt-on-error "guide-final.tex" > pdflatex-pass3.log 2>&1 || {
    print_error "Third LaTeX compilation failed"
    echo "Check log file: $BUILD_DIR/pdflatex-pass3.log"
    tail -50 pdflatex-pass3.log
    exit 1
}
echo "  ✓ Third pass complete"
echo ""

# Copy final PDF to output directory
cp "$BUILD_DIR/guide-final.pdf" "$OUTPUT_PDF"

# Get PDF stats
PDF_SIZE=$(du -h "$OUTPUT_PDF" | cut -f1)
PDF_PAGES=$(pdfinfo "$OUTPUT_PDF" 2>/dev/null | grep "Pages:" | awk '{print $2}' || echo "unknown")

# Print success message
echo ""
echo -e "${GREEN}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
echo -e "${GREEN}✓ PDF Generation Complete!${NC}"
echo -e "${GREEN}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
echo ""
echo -e "  ${BLUE}Output:${NC}  $OUTPUT_PDF"
echo -e "  ${BLUE}Size:${NC}    $PDF_SIZE"
echo -e "  ${BLUE}Pages:${NC}   $PDF_PAGES"
echo ""
echo -e "  ${YELLOW}Build artifacts:${NC} $BUILD_DIR"
echo ""
echo "To open the PDF:"
if [[ "$OS" == "macos" ]]; then
    echo "  open '$OUTPUT_PDF'"
else
    echo "  xdg-open '$OUTPUT_PDF'"
fi
echo ""

# Deactivate virtual environment
deactivate

# Offer to clean up build directory
read -p "Clean up build directory? (y/N) " -n 1 -r
echo
if [[ $REPLY =~ ^[Yy]$ ]]; then
    rm -rf "$BUILD_DIR"
    echo "  ✓ Build directory cleaned"
fi
