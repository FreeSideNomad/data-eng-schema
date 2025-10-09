#!/usr/bin/env python3
"""
Create LaTeX header file with custom styling for the PDF.
"""

import sys
from pathlib import Path


LATEX_HEADER = r"""
% Document class and basic setup
\usepackage[utf8]{inputenc}
\usepackage[T1]{fontenc}

% Page geometry - more compact for technical content
\usepackage[
    paperwidth=8.5in,
    paperheight=11in,
    margin=1in,
    top=1.2in,
    bottom=1.2in
]{geometry}

% Font setup - professional and readable
\usepackage{libertine}
\usepackage[libertine]{newtxmath}
\usepackage[scaled=0.9]{DejaVuSansMono}

% Colors for code and links
\usepackage{xcolor}
\definecolor{codegray}{rgb}{0.95,0.95,0.95}
\definecolor{codeframe}{rgb}{0.7,0.7,0.7}
\definecolor{linkcolor}{rgb}{0.2,0.2,0.6}
\definecolor{urlcolor}{rgb}{0.2,0.4,0.6}

% Better tables
\usepackage{booktabs}
\usepackage{longtable}
\usepackage{array}

% Code listings with syntax highlighting
\usepackage{listings}
\usepackage{fancyvrb}

\lstset{
    backgroundcolor=\color{codegray},
    basicstyle=\footnotesize\ttfamily,
    breaklines=true,
    captionpos=b,
    commentstyle=\color{green!40!black},
    frame=single,
    framesep=3pt,
    frameround=tttt,
    rulecolor=\color{codeframe},
    keywordstyle=\color{blue!80!black}\bfseries,
    numbers=left,
    numberstyle=\tiny\color{gray},
    numbersep=8pt,
    stringstyle=\color{red!60!black},
    showstringspaces=false,
    tabsize=2,
    xleftmargin=15pt,
    xrightmargin=5pt
}

% Language definitions for code
\lstdefinelanguage{yaml}{
    keywords={true,false,null,yes,no},
    keywordstyle=\color{blue!80!black}\bfseries,
    sensitive=false,
    comment=[l]{\#},
    morecomment=[s]{/*}{*/},
    commentstyle=\color{green!40!black},
    stringstyle=\color{red!60!black},
    morestring=[b]',
    morestring=[b]"
}

% Hyperlinks
\usepackage{hyperref}
\hypersetup{
    colorlinks=true,
    linkcolor=linkcolor,
    urlcolor=urlcolor,
    citecolor=linkcolor,
    bookmarks=true,
    bookmarksnumbered=true,
    pdfpagemode=UseOutlines,
    pdftitle={Comprehensive Guide to Modern Data Engineering},
    pdfauthor={Data Engineering Community},
    pdfsubject={Data Engineering Patterns and Best Practices},
    pdfkeywords={data engineering, patterns, lakehouse, streaming, CDC, ETL}
}

% Index generation
\usepackage{makeidx}
\makeindex

% Better section formatting
\usepackage{titlesec}
\titleformat{\chapter}[display]
    {\normalfont\huge\bfseries}{\chaptertitlename\ \thechapter}{20pt}{\Huge}
\titleformat{\section}
    {\normalfont\Large\bfseries}{\thesection}{1em}{}
\titleformat{\subsection}
    {\normalfont\large\bfseries}{\thesubsection}{1em}{}

% Headers and footers
\usepackage{fancyhdr}
\pagestyle{fancy}
\fancyhf{}
\fancyhead[LE,RO]{\thepage}
\fancyhead[RE]{\leftmark}
\fancyhead[LO]{\rightmark}
\renewcommand{\headrulewidth}{0.4pt}
\renewcommand{\footrulewidth}{0pt}

% Better list formatting
\usepackage{enumitem}
\setlist{noitemsep,topsep=5pt,parsep=0pt,partopsep=0pt}

% Graphics
\usepackage{graphicx}
\usepackage{float}

% Captions
\usepackage{caption}
\captionsetup{
    font=small,
    labelfont=bf,
    format=hang,
    justification=justified
}

% Quote blocks
\usepackage{framed}
\usepackage{quoting}

% Better footnotes
\usepackage{footnote}

% Line spacing
\usepackage{setspace}
\setstretch{1.1}

% Prevent widows and orphans
\widowpenalty=10000
\clubpenalty=10000

% PDF bookmarks depth
\setcounter{tocdepth}{2}
\setcounter{secnumdepth}{3}

% Custom commands
\newcommand{\patternref}[1]{\texttt{#1}}
\newcommand{\code}[1]{\texttt{#1}}

% Table of contents formatting
\usepackage{tocloft}
\setlength{\cftbeforechapskip}{8pt}
\setlength{\cftbeforesecskip}{3pt}

% Microtype for better typography
\usepackage[final]{microtype}

% Allow flexible spacing
\emergencystretch=1em
\tolerance=5000
\hbadness=5000
"""


def main():
    if len(sys.argv) != 2:
        print("Usage: create-latex-header.py <output-header.tex>")
        sys.exit(1)

    output_file = Path(sys.argv[1])

    print(f"Creating LaTeX header file...")
    output_file.write_text(LATEX_HEADER, encoding='utf-8')

    print(f"✓ Created {output_file}")
    print("  - Professional fonts (Libertine, DejaVu Sans Mono)")
    print("  - Syntax-highlighted code blocks")
    print("  - Clickable TOC and index")
    print("  - Custom formatting for technical content")


if __name__ == '__main__':
    main()
