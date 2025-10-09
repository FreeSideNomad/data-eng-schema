#!/bin/bash
# Update version across all project files
# Usage: ./update_version.sh 0.2.0

set -e

VERSION=${1:-"0.2.0"}
DATE=$(date +%Y-%m-%d)

echo "Updating project to version $VERSION (date: $DATE)"

# Update YAML frontmatter files
echo "Updating YAML frontmatter..."
find . -name "*.md" -type f -exec sed -i.bak "s/^version: .*/version: $VERSION/" {} \;
find . -name "*.yaml" -type f -exec sed -i.bak "s/^version: .*/version: $VERSION/" {} \;
find . -name "*.yml" -type f -exec sed -i.bak "s/^version: .*/version: $VERSION/" {} \;

# Update last_updated dates
echo "Updating last_updated dates..."
find . -name "*.md" -type f -exec sed -i.bak "s/^last_updated: .*/last_updated: $DATE/" {} \;
find . -name "*.yaml" -type f -exec sed -i.bak "s/^last_updated: .*/last_updated: $DATE/" {} \;

# Clean up backup files
echo "Cleaning up backup files..."
find . -name "*.bak" -delete

echo "✅ Version updated to $VERSION"
echo "✅ Last updated dates set to $DATE"
echo ""
echo "Next steps:"
echo "1. Review changes: git diff"
echo "2. Run validation: python tools/scripts/run_all_validations.py"
echo "3. Commit: git add . && git commit -m \"Release v$VERSION\""
echo "4. Tag: git tag -a v$VERSION -m \"Release v$VERSION\""
echo "5. Push: git push && git push --tags"
