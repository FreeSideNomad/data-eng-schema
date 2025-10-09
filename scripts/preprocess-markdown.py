#!/usr/bin/env python3
"""
Preprocess markdown file for PDF generation.
- Extract and format frontmatter
- Add index entries for key terms
- Improve code block formatting
- Add page breaks before major sections
"""

import re
import sys
from pathlib import Path


def extract_frontmatter(content):
    """Extract YAML frontmatter and return metadata and clean content."""
    frontmatter_pattern = r'^---\n(.*?)\n---\n'
    match = re.match(frontmatter_pattern, content, re.DOTALL)

    if match:
        frontmatter = match.group(1)
        content_without_fm = content[match.end():]

        # Parse frontmatter
        metadata = {}
        for line in frontmatter.split('\n'):
            if ':' in line:
                key, value = line.split(':', 1)
                metadata[key.strip()] = value.strip()

        return metadata, content_without_fm

    return {}, content


def add_index_entries(content):
    """Add LaTeX index entries for pattern references and key terms."""

    # Pattern references: pat-something, ant-something
    def index_pattern(match):
        pattern_uid = match.group(1)
        pattern_name = pattern_uid.replace('-', ' ').title()
        return f"\\index{{{pattern_name}@\\texttt{{{pattern_uid}}}}}({pattern_uid})"

    content = re.sub(r'\(([ap][a-z]+-[a-z-]+)\)', index_pattern, content)

    # Key terms in bold (first occurrence in each chapter)
    key_terms = [
        'idempotent', 'exactly-once', 'watermarking', 'CDC', 'medallion',
        'bronze', 'silver', 'gold', 'lakehouse', 'SCD Type 2',
        'deduplication', 'compaction', 'partitioning', 'lineage',
        'data contract', 'schema evolution', 'circuit breaker', 'DLQ',
        'streaming', 'micro-batch', 'batch processing'
    ]

    chapter_starts = [m.start() for m in re.finditer(r'^## Chapter', content, re.MULTILINE)]

    for term in key_terms:
        # Find first bold occurrence of term in each chapter
        pattern = rf'\*\*({re.escape(term)})\*\*'

        for i, chapter_start in enumerate(chapter_starts):
            chapter_end = chapter_starts[i + 1] if i + 1 < len(chapter_starts) else len(content)
            chapter_content = content[chapter_start:chapter_end]

            # Replace first occurrence in this chapter
            def add_index(match):
                return f"\\index{{{match.group(1)}}}**{match.group(1)}**"

            new_chapter = re.sub(pattern, add_index, chapter_content, count=1, flags=re.IGNORECASE)
            content = content[:chapter_start] + new_chapter + content[chapter_end:]

    return content


def improve_code_blocks(content):
    """Improve code block formatting for LaTeX."""

    # Add language hints to unlabeled code blocks
    def add_language_hint(match):
        code = match.group(1)
        # Detect language from content
        if 'def ' in code or 'import ' in code or 'class ' in code:
            return f'```python\n{code}\n```'
        elif 'SELECT' in code or 'FROM' in code or 'WHERE' in code:
            return f'```sql\n{code}\n```'
        elif 'version:' in code or 'uid:' in code:
            return f'```yaml\n{code}\n```'
        elif '#!/bin/bash' in code or 'echo' in code:
            return f'```bash\n{code}\n```'
        else:
            return match.group(0)

    # Find code blocks without language specifier
    content = re.sub(r'```\n(.*?)\n```', add_language_hint, content, flags=re.DOTALL)

    return content


def add_page_breaks(content):
    """Add page breaks before major sections."""

    # Add page break before each Part heading
    content = re.sub(r'\n(\*\*Part \d+:.*?\*\*)', r'\n\\newpage\n\n\\1', content)

    # Add page break before Chapter 12 and 13
    content = re.sub(r'\n(## Chapter 1[23]:)', r'\n\\newpage\n\n\\1', content)

    return content


def format_title_page(metadata):
    """Create a formatted title page."""
    title_page = """\\begin{titlepage}
\\centering
\\vspace*{2cm}

{\\Huge\\bfseries The Comprehensive Guide to Modern Data Engineering\\par}

\\vspace{1cm}

{\\Large Based on Data Engineering Taxonomy v0.2.0\\par}

\\vspace{2cm}

{\\large
Audience: Intermediate to Senior Engineers, Architects\\par
Estimated Reading Time: 4-6 hours\\par
}

\\vspace{3cm}

{\\large
Version: """ + metadata.get('version', '0.2.0') + """\\par
Last Updated: """ + metadata.get('last_updated', '2025-10-09') + """\\par
Status: """ + metadata.get('status', 'Draft').title() + """\\par
}

\\vfill

{\\large
Generated with Claude Code\\par
Based on Production Data Engineering Patterns\\par
}

\\vspace{1cm}

{\\small """ + metadata.get('last_updated', '2025') + """\\par}

\\end{titlepage}

\\newpage

"""
    return title_page


def main():
    if len(sys.argv) != 3:
        print("Usage: preprocess-markdown.py <input.md> <output.md>")
        sys.exit(1)

    input_file = Path(sys.argv[1])
    output_file = Path(sys.argv[2])

    print(f"Reading {input_file}...")
    content = input_file.read_text(encoding='utf-8')

    print("Extracting frontmatter...")
    metadata, content = extract_frontmatter(content)

    print("Adding index entries...")
    content = add_index_entries(content)

    print("Improving code blocks...")
    content = improve_code_blocks(content)

    print("Adding page breaks...")
    content = add_page_breaks(content)

    print("Formatting title page...")
    title_page = format_title_page(metadata)

    # Combine title page and content
    final_content = title_page + content

    print(f"Writing to {output_file}...")
    output_file.write_text(final_content, encoding='utf-8')

    print(f"✓ Preprocessing complete!")
    print(f"  - Extracted metadata: {len(metadata)} fields")
    print(f"  - Added index entries for patterns")
    print(f"  - Improved code formatting")
    print(f"  - Added strategic page breaks")


if __name__ == '__main__':
    main()
