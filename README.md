# rumen.news

A gothic-styled static news site that displays verified research from the rumen content pipeline.

## Features

- **Gothic Newspaper Aesthetic**: Elegant serif typography, ornate borders, and vintage newspaper design
- **Dark Mode**: Full dark mode support with smooth transitions
- **Chronological Timeline**: Articles organized by date with automatic grouping
- **Client-Side Search**: Fast, no-server search functionality
- **Mobile Responsive**: Optimized for all screen sizes
- **Live Updates**: Automatically regenerates when new content arrives from rumen

## Quick Start

```bash
# Build and start the container
./run-docker.sh build
./run-docker.sh start

# View logs
./run-docker.sh logs

# Stop the container
./run-docker.sh stop

# Rebuild and restart
./run-docker.sh rebuild
```

## Architecture

The site is generated automatically from markdown files in `/home/ber/ruminantia/rumen/bolus/rehydrate/`.

### Components

- **Python Generator** (`src/generator.py`): Parses markdown and generates static HTML
- **HTML Templates** (`src/templates/`): Jinja-style templates with placeholder substitution
- **Gothic CSS** (`src/static/css/style.css`): Dark-first styling with responsive design
- **Search** (`src/static/js/search.js`): Client-side search using JSON index

### File Structure

```
news/
├── src/
│   ├── generator.py          # Main generator script
│   ├── templates/
│   │   ├── index.html        # Timeline/directory page
│   │   └── article.html      # Single article page
│   └── static/
│       ├── css/
│       │   └── style.css     # Gothic newspaper styling
│       └── js/
│           └── search.js     # Client-side search
├── output/                   # Generated HTML (gitignored)
├── Dockerfile
├── docker-compose.yml
├── run-docker.sh
└── README.md
```

## Configuration

Environment variables in `docker-compose.yml`:

- `REHYDRATE_PATH`: Path to rehydrate output (default: `/app/bolus/rehydrate`)
- `OUTPUT_PATH`: Where to generate HTML (default: `/app/output`)
- `SITE_URL`: Site URL for links (default: `http://localhost:8080`)

## Design Principles

### Gothic Newspaper Aesthetic

- **Typography**: Playfair Display (headings) + Merriweather (body)
- **Color Palette**: Black/white/gray with crimson accents
- **Borders**: Ornate gradient and double borders
- **Layout**: Single-column, serif fonts, generous spacing

### Dark Mode

- Dark-first design (defaults to dark mode)
- Smooth color transitions
- High contrast for readability
- Persisted preference in localStorage

### Mobile Responsive

- Fluid typography
- Stacked layouts on small screens
- Optimized touch targets
- Print-friendly styles

## Content Processing

1. **Scan**: Generator scans rehydrate directory for `.md` files
2. **Parse**: Extracts metadata, executive summary, and sections
3. **Generate**: Creates HTML for each article and index page
4. **Watch**: Monitors for changes and regenerates automatically

## Search

Client-side search uses:
- JSON index of all articles (`search-index.json`)
- Title and summary matching
- Live search with 300ms debounce
- Top 10 results with highlighting

## Development

```bash
# Run generator locally (for testing)
python3 src/generator.py

# View generated site
cd output/
python3 -m http.server 8080
```

## Integration with Rumen

The container mounts the rehydrate output from rumen:

```yaml
volumes:
  - /home/ber/ruminantia/rumen/bolus/rehydrate:/app/bolus/rehydrate:ro
  - ./output:/app/output
```

This ensures automatic updates whenever rumen produces new content.

## License

Same as parent rumen project.
