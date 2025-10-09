#!/bin/bash
#
# Check if all dependencies for PDF generation are installed
#

set -e

# Colors
GREEN='\033[0;32m'
RED='\033[0;31m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

echo -e "${BLUE}==> Checking PDF Generation Dependencies${NC}"
echo ""

ALL_OK=true

# Check Python
echo -n "Python 3.8+: "
if command -v python3 &> /dev/null; then
    VERSION=$(python3 --version | awk '{print $2}')
    MAJOR=$(echo $VERSION | cut -d. -f1)
    MINOR=$(echo $VERSION | cut -d. -f2)
    if [ "$MAJOR" -ge 3 ] && [ "$MINOR" -ge 8 ]; then
        echo -e "${GREEN}✓ Found ($VERSION)${NC}"
    else
        echo -e "${YELLOW}⚠ Found but too old ($VERSION, need 3.8+)${NC}"
        ALL_OK=false
    fi
else
    echo -e "${RED}✗ Not found${NC}"
    ALL_OK=false
fi

# Check pandoc
echo -n "pandoc: "
if command -v pandoc &> /dev/null; then
    VERSION=$(pandoc --version | head -1 | awk '{print $2}')
    echo -e "${GREEN}✓ Found ($VERSION)${NC}"
else
    echo -e "${RED}✗ Not found${NC}"
    ALL_OK=false
fi

# Check pdflatex
echo -n "pdflatex: "
if command -v pdflatex &> /dev/null; then
    VERSION=$(pdflatex --version | head -1 | awk '{print $3}')
    echo -e "${GREEN}✓ Found ($VERSION)${NC}"
else
    echo -e "${RED}✗ Not found${NC}"
    ALL_OK=false
fi

# Check makeindex
echo -n "makeindex: "
if command -v makeindex &> /dev/null; then
    echo -e "${GREEN}✓ Found${NC}"
else
    echo -e "${YELLOW}⚠ Not found (optional, but recommended)${NC}"
fi

# Check MacPorts (macOS only)
if [[ "$OSTYPE" == "darwin"* ]]; then
    echo -n "MacPorts: "
    if command -v port &> /dev/null; then
        VERSION=$(port version | awk '{print $2}')
        echo -e "${GREEN}✓ Found ($VERSION)${NC}"
    else
        echo -e "${YELLOW}⚠ Not found${NC}"
        echo -e "  ${BLUE}Install from: https://www.macports.org/install.php${NC}"
    fi
fi

echo ""

if [ "$ALL_OK" = true ]; then
    echo -e "${GREEN}✓ All required dependencies are installed!${NC}"
    echo ""
    echo "You can now run:"
    echo "  ./generate-pdf.sh"
    exit 0
else
    echo -e "${RED}✗ Missing required dependencies${NC}"
    echo ""
    echo "Installation instructions:"
    echo ""

    if [[ "$OSTYPE" == "darwin"* ]]; then
        echo "macOS (using MacPorts):"
        echo ""
        if ! command -v port &> /dev/null; then
            echo "  1. Install MacPorts from:"
            echo "     https://www.macports.org/install.php"
            echo ""
        fi
        if ! command -v pandoc &> /dev/null; then
            echo "  2. Install pandoc:"
            echo "     sudo port install pandoc"
            echo ""
        fi
        if ! command -v pdflatex &> /dev/null; then
            echo "  3. Install LaTeX:"
            echo "     sudo port install texlive"
            echo ""
        fi
    else
        echo "Linux (Ubuntu/Debian):"
        echo ""
        if ! command -v pandoc &> /dev/null; then
            echo "  1. Install pandoc:"
            echo "     sudo apt-get install pandoc"
            echo ""
        fi
        if ! command -v pdflatex &> /dev/null; then
            echo "  2. Install LaTeX:"
            echo "     sudo apt-get install texlive-latex-base texlive-latex-extra"
            echo ""
        fi
    fi

    echo "After installing dependencies, run this script again to verify."
    exit 1
fi
