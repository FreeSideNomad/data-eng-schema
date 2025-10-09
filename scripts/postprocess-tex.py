#!/usr/bin/env python3
"""
Post-process generated LaTeX file to add index and improve formatting.
"""

import re
import sys
from pathlib import Path


def add_index_to_end(content):
    r"""Add index generation command before \end{document}."""

    # Find the last \end{document}
    if r'\end{document}' in content:
        # Add index before closing document
        index_section = r"""
\newpage
\addcontentsline{toc}{chapter}{Index}
\printindex

"""
        content = content.replace(r'\end{document}', index_section + r'\end{document}')

    return content


def improve_toc(content):
    """Improve table of contents formatting - ensure title page comes before TOC."""

    # Check if TOC already exists
    toc_pos = content.find(r'\tableofcontents')
    titlepage_start = content.find(r'\begin{titlepage}')
    titlepage_end = content.find(r'\end{titlepage}')

    if toc_pos != -1 and titlepage_start != -1:
        # If TOC appears before title page, move TOC after title page
        if toc_pos < titlepage_start:
            # Extract and remove TOC from its current position
            toc_pattern = r'\\tableofcontents\s*'
            toc_match = re.search(toc_pattern, content)
            if toc_match:
                content = content[:toc_match.start()] + content[toc_match.end():]

                # Recalculate titlepage_end after content change
                titlepage_end = content.find(r'\end{titlepage}')

                # Add TOC after title page with proper depth
                toc_commands = r"""
\newpage
\setcounter{tocdepth}{2}
\tableofcontents
\newpage

"""
                insert_pos = content.find('\n', titlepage_end) + 1
                content = content[:insert_pos] + toc_commands + content[insert_pos:]
        # If TOC is already after title page, ensure proper spacing
        elif toc_pos > titlepage_end:
            # TOC is in correct position, just ensure spacing
            pass
    elif toc_pos == -1 and titlepage_end != -1:
        # No TOC exists, add it after title page with proper depth
        toc_commands = r"""
\newpage
\setcounter{tocdepth}{2}
\tableofcontents
\newpage

"""
        insert_pos = content.find('\n', titlepage_end) + 1
        content = content[:insert_pos] + toc_commands + content[insert_pos:]

    return content


def fix_code_blocks(content):
    """Improve code block formatting in LaTeX."""

    # Replace verbatim environments with lstlisting for better formatting
    def replace_verbatim(match):
        code = match.group(1)
        # Detect language
        if 'def ' in code or 'import ' in code:
            lang = 'python'
        elif 'SELECT' in code or 'FROM' in code:
            lang = 'sql'
        elif 'version:' in code or 'uid:' in code:
            lang = 'yaml'
        elif '#!/bin/bash' in code or 'echo ' in code:
            lang = 'bash'
        else:
            lang = 'text'

        return f'\\begin{{lstlisting}}[language={lang}]\n{code}\n\\end{{lstlisting}}'

    # This is a simple approach - pandoc usually handles this better
    # content = re.sub(r'\\begin{verbatim}(.*?)\\end{verbatim}', replace_verbatim, content, flags=re.DOTALL)

    return content


def add_chapter_labels(content):
    """Add labels to chapters for better cross-referencing."""

    def add_label(match):
        chapter_num = match.group(1)
        chapter_title = match.group(2)
        label = f"chap:{chapter_title.lower().replace(' ', '-').replace(':', '')[:30]}"
        return f"\\chapter{{{chapter_title}}}\\label{{{label}}}"

    content = re.sub(
        r'\\chapter{(Chapter \d+: )(.*?)}',
        add_label,
        content
    )

    return content


def improve_spacing(content):
    """Improve spacing around sections and code blocks."""

    # Add space before subsections
    content = re.sub(r'(\\subsection{)', r'\n\\vspace{0.3cm}\n\1', content)

    # Add space after code listings
    content = re.sub(r'(\\end{lstlisting})', r'\1\n\\vspace{0.2cm}\n', content)

    return content


def main():
    if len(sys.argv) != 3:
        print("Usage: postprocess-tex.py <input.tex> <output.tex>")
        sys.exit(1)

    input_file = Path(sys.argv[1])
    output_file = Path(sys.argv[2])

    print(f"Reading {input_file}...")
    content = input_file.read_text(encoding='utf-8')

    print("Adding index...")
    content = add_index_to_end(content)

    print("Improving TOC...")
    content = improve_toc(content)

    print("Adding chapter labels...")
    content = add_chapter_labels(content)

    print("Improving spacing...")
    content = improve_spacing(content)

    print(f"Writing to {output_file}...")
    output_file.write_text(content, encoding='utf-8')

    print(f"✓ Post-processing complete!")


if __name__ == '__main__':
    main()
