#!/usr/bin/env python3
"""
Create LaTeX header file with custom styling for the PDF.
"""

import sys
from pathlib import Path


LATEX_HEADER = r"""
% Note: Many packages are loaded by pandoc already
% Only add packages that don't conflict or aren't loaded by pandoc

% Unicode support for box-drawing and special characters
\usepackage{newunicodechar}
% Box-drawing characters
\DeclareUnicodeCharacter{250C}{+}  % ┌
\DeclareUnicodeCharacter{2510}{+}  % ┐
\DeclareUnicodeCharacter{2514}{+}  % └
\DeclareUnicodeCharacter{2518}{+}  % ┘
\DeclareUnicodeCharacter{251C}{+}  % ├
\DeclareUnicodeCharacter{2524}{+}  % ┤
\DeclareUnicodeCharacter{252C}{+}  % ┬
\DeclareUnicodeCharacter{2534}{+}  % ┴
\DeclareUnicodeCharacter{253C}{+}  % ┼
\DeclareUnicodeCharacter{2500}{-}  % ─
\DeclareUnicodeCharacter{2502}{|}  % │
\DeclareUnicodeCharacter{2192}{->} % →
\DeclareUnicodeCharacter{2190}{<-} % ←
\DeclareUnicodeCharacter{2022}{*}  % •
% Status symbols
\DeclareUnicodeCharacter{2713}{[OK]} % ✓
\DeclareUnicodeCharacter{2717}{[X]}  % ✗
\DeclareUnicodeCharacter{26A0}{[!]}  % ⚠
\DeclareUnicodeCharacter{2139}{[i]}  % ℹ
% Greek letters
\DeclareUnicodeCharacter{03B1}{$\alpha$}     % α
\DeclareUnicodeCharacter{03B2}{$\beta$}      % β
\DeclareUnicodeCharacter{03B3}{$\gamma$}     % γ
\DeclareUnicodeCharacter{03B4}{$\delta$}     % δ
\DeclareUnicodeCharacter{03B5}{$\epsilon$}   % ε
\DeclareUnicodeCharacter{03BB}{$\lambda$}    % λ
\DeclareUnicodeCharacter{03BC}{$\mu$}        % μ
\DeclareUnicodeCharacter{03C0}{$\pi$}        % π
\DeclareUnicodeCharacter{03C3}{$\sigma$}     % σ
\DeclareUnicodeCharacter{03C4}{$\tau$}       % τ
\DeclareUnicodeCharacter{03A3}{$\Sigma$}     % Σ
% Mathematical symbols
\DeclareUnicodeCharacter{2248}{$\approx$}    % ≈
\DeclareUnicodeCharacter{2264}{$\leq$}       % ≤
\DeclareUnicodeCharacter{2265}{$\geq$}       % ≥
\DeclareUnicodeCharacter{00B1}{$\pm$}        % ±
\DeclareUnicodeCharacter{00D7}{$\times$}     % ×
\DeclareUnicodeCharacter{00F7}{$\div$}       % ÷
\DeclareUnicodeCharacter{221E}{$\infty$}     % ∞
\DeclareUnicodeCharacter{2260}{$\neq$}       % ≠

% Font setup - professional and readable
% Note: Only load if not already loaded by pandoc
\IfFileExists{libertine.sty}{
    \usepackage{libertine}
    \usepackage[libertine]{newtxmath}
}{}

% Modern monospace font for code (like VS Code)
\IfFileExists{DejaVuSansMono.sty}{
    \usepackage[scaled=0.9]{DejaVuSansMono}
}{
    % Fallback to Inconsolata if DejaVu not available
    \IfFileExists{inconsolata.sty}{
        \usepackage[scaled=0.9]{inconsolata}
    }{}
}

% Colors for code and links (safe to define)
\usepackage{xcolor}
\definecolor{codegray}{rgb}{0.95,0.95,0.95}
\definecolor{codeframe}{rgb}{0.7,0.7,0.7}
\definecolor{linkcolor}{rgb}{0.2,0.2,0.6}
\definecolor{urlcolor}{rgb}{0.2,0.4,0.6}

% Code listings - only if not using pandoc's highlighting
\usepackage{listings}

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

% Keep code blocks together - avoid breaking across pages
% If less than 5 lines fit on current page, move whole block to next page
\usepackage{needspace}
\let\oldShaded\Shaded
\let\oldendShaded\endShaded
\renewenvironment{Shaded}{%
    \needspace{5\baselineskip}%
    \oldShaded
}{%
    \oldendShaded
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

% Index generation - safe to add
\usepackage{makeidx}
\makeindex

% Better section formatting - may conflict, use conditionally
\IfFileExists{titlesec.sty}{
    \usepackage{titlesec}
    \titleformat{\chapter}[display]
        {\normalfont\huge\bfseries}{\chaptertitlename\ \thechapter}{20pt}{\Huge}
    \titleformat{\section}
        {\normalfont\Large\bfseries}{\thesection}{1em}{}
    \titleformat{\subsection}
        {\normalfont\large\bfseries}{\thesubsection}{1em}{}
}{}

% Headers and footers
\IfFileExists{fancyhdr.sty}{
    \usepackage{fancyhdr}
    \pagestyle{fancy}
    \fancyhf{}
    \fancyhead[LE,RO]{\thepage}
    \fancyhead[RE]{\leftmark}
    \fancyhead[LO]{\rightmark}
    \renewcommand{\headrulewidth}{0.4pt}
    \renewcommand{\footrulewidth}{0pt}
}{}

% Line spacing
\IfFileExists{setspace.sty}{
    \usepackage{setspace}
    \setstretch{1.1}
}{}

% Prevent widows and orphans
\widowpenalty=10000
\clubpenalty=10000

% PDF bookmarks depth
\setcounter{tocdepth}{2}
\setcounter{secnumdepth}{3}

% Custom commands
\newcommand{\patternref}[1]{\texttt{#1}}
\newcommand{\code}[1]{\texttt{#1}}

% Allow flexible spacing
\emergencystretch=1em
\tolerance=5000
\hbadness=5000

% Table formatting - left-align columns and improve header alignment
\usepackage{tabularx}
\renewcommand{\arraystretch}{1.3}  % Increase row spacing
% Override longtable defaults for better alignment
\setlength{\LTleft}{0pt}
\setlength{\LTright}{0pt}
% Make table headers bold and ensure left alignment
\usepackage{etoolbox}
\AtBeginEnvironment{longtable}{%
    \renewcommand{\toprule}{\hline\hline}%
    \renewcommand{\midrule}{\hline}%
    \renewcommand{\bottomrule}{\hline\hline}%
}
"""


def main():
    if len(sys.argv) != 2:
        print("Usage: create-latex-header.py <output-header.tex>")
        sys.exit(1)

    output_file = Path(sys.argv[1])

    print(f"Creating LaTeX header file...")
    output_file.write_text(LATEX_HEADER, encoding='utf-8')

    print(f"✓ Created {output_file}")
    print("  - Professional fonts (Libertine body, DejaVu Sans Mono code)")
    print("  - Modern monospace font for code (VS Code style)")
    print("  - Syntax-highlighted code blocks")
    print("  - Clickable TOC and index")
    print("  - Custom formatting for technical content")


if __name__ == '__main__':
    main()
