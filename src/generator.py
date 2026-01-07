#!/usr/bin/env python3
"""
rumen.news - Static site generator for rehydrate output
Parses markdown files from rehydrate step and generates gothic news site
"""

import os
import re
import json
import shutil
from datetime import datetime
from pathlib import Path
from typing import List, Dict, Any
import markdown
from markdown.extensions import toc, tables


class Article:
    """Represents a single news article"""

    def __init__(self, filepath: Path):
        self.filepath = filepath
        self.metadata = {}
        self.content = ""
        self.sections = {}
        self.executive_summary = ""
        self.slug = ""
        self.parse()

    def parse(self):
        """Parse markdown file into metadata and sections"""
        with open(self.filepath, 'r', encoding='utf-8') as f:
            content = f.read()

        # Parse YAML frontmatter
        if content.startswith('---'):
            _, fm, rest = content.split('---', 2)
            for line in fm.strip().split('\n'):
                if ':' in line:
                    key, value = line.split(':', 1)
                    self.metadata[key.strip()] = value.strip()
            content = rest.strip()

        # Extract Executive Summary (Section 0)
        if '## 0. Executive Summary' in content:
            parts = content.split('## 0. Executive Summary', 1)
            if len(parts) > 1:
                summary_part = parts[1].split('##')[0].strip()
                self.executive_summary = summary_part

        # Extract article title from metadata or first heading
        if 'title' in self.metadata:
            self.title = self.metadata['title']
        else:
            match = re.search(r'^#\s+(.+)$', content, re.MULTILINE)
            self.title = match.group(1) if match else "Untitled Article"

        # Extract date from filename or metadata
        # Look for dates in format YYYYMMDD (2025-2029, valid month/day)
        date_match = re.search(r'(20[2-5][0-9])(0[1-9]|1[0-2])(0[1-9]|[12][0-9]|3[01])', self.filepath.name)
        if date_match:
            year, month, day = date_match.groups()
            try:
                self.date = datetime(int(year), int(month), int(day))
            except ValueError:
                # Invalid date (e.g., February 30), fall back to mtime
                self.date = datetime.fromtimestamp(self.filepath.stat().st_mtime)
        elif 'date' in self.metadata:
            self.date = datetime.strptime(self.metadata['date'], '%Y-%m-%d')
        else:
            self.date = datetime.fromtimestamp(self.filepath.stat().st_mtime)

        # Create slug from filename
        self.slug = self.filepath.stem.replace('rehydrate_', '', 1)

        # Parse sections
        current_section = None
        current_content = []
        section_pattern = re.compile(r'^##\s+(\d+\.\d+|\d+)\.\s+(.+)$', re.MULTILINE)

        for line in content.split('\n'):
            match = section_pattern.match(line)
            if match:
                # Save previous section
                if current_section:
                    self.sections[current_section] = '\n'.join(current_content)
                # Start new section
                current_section = match.group(2)
                current_content = []
            else:
                current_content.append(line)

        # Save last section
        if current_section:
            self.sections[current_section] = '\n'.join(current_content)

        # Store full markdown content
        self.content = content

    def to_dict(self) -> Dict[str, Any]:
        """Convert article to dictionary for JSON serialization"""
        return {
            'title': self.title,
            'slug': self.slug,
            'date': self.date.isoformat(),
            'date_formatted': self.date.strftime('%B %d, %Y'),
            'executive_summary': self.executive_summary,
            'filepath': str(self.filepath),
            'metadata': self.metadata
        }


class SiteGenerator:
    """Generates static HTML site from rehydrate articles"""

    def __init__(self, rehydrate_path: str, output_path: str, site_url: str = 'http://localhost:8002'):
        self.rehydrate_path = Path(rehydrate_path)
        self.output_path = Path(output_path)
        self.site_url = site_url
        self.articles: List[Article] = []

    def scan_articles(self):
        """Scan rehydrate directory for markdown files"""
        print(f"Scanning {self.rehydrate_path} for articles...")

        md_files = list(self.rehydrate_path.rglob('*.md'))
        print(f"Found {len(md_files)} markdown files")

        for md_file in md_files:
            try:
                article = Article(md_file)
                self.articles.append(article)
                print(f"  ✓ Parsed: {article.title[:50]}...")
            except Exception as e:
                print(f"  ✗ Error parsing {md_file.name}: {e}")

        # Sort by date descending
        self.articles.sort(key=lambda a: a.date, reverse=True)
        print(f"Total articles: {len(self.articles)}")

    def generate_article_html(self, article: Article) -> str:
        """Generate HTML for a single article"""
        # Convert markdown to HTML
        html_content = markdown.markdown(
            article.content,
            extensions=['tables', 'toc']
        )

        # Read article template
        template_path = Path(__file__).parent / 'templates' / 'article.html'
        with open(template_path, 'r', encoding='utf-8') as f:
            template = f.read()

        # Replace placeholders
        html = template.replace('{{title}}', article.title)
        html = html.replace('{{date}}', article.date.strftime('%B %d, %Y'))
        html = html.replace('{{content}}', html_content)
        html = html.replace('{{site_url}}', self.site_url)
        html = html.replace('{{slug}}', article.slug)

        return html

    def generate_index_html(self) -> str:
        """Generate index page with chronological listing"""
        template_path = Path(__file__).parent / 'templates' / 'index.html'
        with open(template_path, 'r', encoding='utf-8') as f:
            template = f.read()

        # Generate article listings
        articles_html = ""
        current_date = None

        for article in self.articles:
            # Add date header if changed
            article_date = article.date.strftime('%Y-%m-%d')
            if article_date != current_date:
                if current_date is not None:
                    articles_html += "        </div>\n"
                articles_html += f"""        <div class="date-group">
            <h2 class="date-header">{article.date.strftime('%B %d, %Y')}</h2>
"""
                current_date = article_date

            # Add article preview
            articles_html += f"""            <article class="article-preview">
                <h3><a href="articles/{article.slug}.html">{article.title}</a></h3>
                <p class="summary">{article.executive_summary[:200]}...</p>
            </article>
"""

        if current_date:
            articles_html += "        </div>\n"

        # Replace placeholders
        html = template.replace('{{articles}}', articles_html)
        html = html.replace('{{article_count}}', str(len(self.articles)))
        html = html.replace('{{site_url}}', self.site_url)

        return html

    def generate_search_index(self):
        """Generate JSON search index for client-side search"""
        search_data = [a.to_dict() for a in self.articles]

        output_file = self.output_path / 'search-index.json'
        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump(search_data, f, indent=2)

        print(f"✓ Generated search index with {len(search_data)} articles")

    def copy_static_assets(self):
        """Copy CSS, JS, and other static files"""
        src_static = Path(__file__).parent / 'static'
        dst_static = self.output_path / 'static'

        if dst_static.exists():
            shutil.rmtree(dst_static)

        shutil.copytree(src_static, dst_static)
        # Set permissions on static files
        for root, dirs, files in os.walk(dst_static):
            for d in dirs:
                (Path(root) / d).chmod(0o755)
            for f in files:
                (Path(root) / f).chmod(0o644)
        print("✓ Copied static assets")

        # Copy about.html
        about_template = Path(__file__).parent / 'templates' / 'about.html'
        if about_template.exists():
            with open(about_template, 'r', encoding='utf-8') as f:
                about_html = f.read()
            about_html = about_html.replace('{{site_url}}', self.site_url)
            about_path = self.output_path / 'about.html'
            with open(about_path, 'w', encoding='utf-8') as f:
                f.write(about_html)
            about_path.chmod(0o644)
            print("✓ Copied about.html")

    def generate(self):
        """Generate complete static site"""
        print("=" * 60)
        print("rumen.news - Static Site Generator")
        print("=" * 60)

        # Create output directories
        (self.output_path / 'articles').mkdir(parents=True, exist_ok=True)

        # Scan articles
        self.scan_articles()

        # Generate article pages
        print("\nGenerating article pages...")
        for article in self.articles:
            html = self.generate_article_html(article)
            output_file = self.output_path / 'articles' / f'{article.slug}.html'
            with open(output_file, 'w', encoding='utf-8') as f:
                f.write(html)
            output_file.chmod(0o644)
        print(f"✓ Generated {len(self.articles)} article pages")

        # Generate index page
        print("\nGenerating index page...")
        index_html = self.generate_index_html()
        index_path = self.output_path / 'index.html'
        with open(index_path, 'w', encoding='utf-8') as f:
            f.write(index_html)
        index_path.chmod(0o644)
        print("✓ Generated index page")

        # Generate search index
        print("\nGenerating search index...")
        self.generate_search_index()
        (self.output_path / 'search-index.json').chmod(0o644)

        # Copy static assets
        print("\nCopying static assets...")
        self.copy_static_assets()

        print("\n" + "=" * 60)
        print("✓ Site generation complete!")
        print(f"  Output: {self.output_path}")
        print(f"  Articles: {len(self.articles)}")
        print("=" * 60)


def main():
    """Main entry point"""
    rehydrate_path = os.environ.get('REHYDRATE_PATH', '/app/bolus/rehydrate')
    output_path = os.environ.get('OUTPUT_PATH', '/app/output')
    site_url = os.environ.get('SITE_URL', 'http://localhost:8002')

    generator = SiteGenerator(rehydrate_path, output_path, site_url)
    generator.generate()


if __name__ == '__main__':
    main()
