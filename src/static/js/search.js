/*
 * rumen.news - Client-side Search
 * Simple yet effective search functionality
 */

// Theme toggle
const themeToggle = document.getElementById('theme-toggle');
const themeIcon = themeToggle?.querySelector('.theme-icon');

// Load saved theme
const savedTheme = localStorage.getItem('theme') || 'dark';
document.body.classList.toggle('dark-mode', savedTheme === 'dark');
if (themeIcon) {
    themeIcon.textContent = savedTheme === 'dark' ? '☀️' : '🌙';
}

themeToggle?.addEventListener('click', () => {
    document.body.classList.toggle('dark-mode');
    const isDark = document.body.classList.contains('dark-mode');
    if (themeIcon) {
        themeIcon.textContent = isDark ? '☀️' : '🌙';
    }
    localStorage.setItem('theme', isDark ? 'dark' : 'light');
});

// Search functionality
const searchInput = document.getElementById('search-input');
const searchButton = document.getElementById('search-button');
const searchResults = document.getElementById('search-results');

let searchIndex = [];

// Load search index
async function loadSearchIndex() {
    try {
        const response = await fetch('/search-index.json');
        searchIndex = await response.json();
        console.log(`Loaded ${searchIndex.length} articles into search index`);
    } catch (error) {
        console.error('Failed to load search index:', error);
    }
}

// Perform search
function performSearch(query) {
    if (!query.trim()) {
        searchResults.style.display = 'none';
        return;
    }

    const searchTerms = query.toLowerCase().split(/\s+/).filter(term => term.length > 0);

    // Search through articles
    const results = searchIndex.map(article => {
        let score = 0;
        let matchedFields = [];

        // Search in title
        const titleLower = article.title.toLowerCase();
        searchTerms.forEach(term => {
            if (titleLower.includes(term)) {
                score += 10;
                matchedFields.push('title');
            }
        });

        // Search in executive summary
        if (article.executive_summary) {
            const summaryLower = article.executive_summary.toLowerCase();
            searchTerms.forEach(term => {
                if (summaryLower.includes(term)) {
                    score += 3;
                    if (!matchedFields.includes('summary')) {
                        matchedFields.push('summary');
                    }
                }
            });
        }

        return { article, score, matchedFields };
    })
    .filter(result => result.score > 0)
    .sort((a, b) => b.score - a.score)
    .slice(0, 10); // Limit to 10 results

    displayResults(results, query);
}

// Display search results
function displayResults(results, query) {
    if (results.length === 0) {
        searchResults.innerHTML = `
            <div class="search-result-item">
                <p style="color: var(--text-muted); font-style: italic;">No results found for "${query}"</p>
            </div>
        `;
    } else {
        searchResults.innerHTML = results.map(result => {
            const article = result.article;
            // Highlight matching terms in summary
            let snippet = article.executive_summary || '';
            snippet = snippet.substring(0, 200);
            if (snippet.length === 200) {
                snippet += '...';
            }

            return `
                <div class="search-result-item">
                    <h3><a href="/articles/${article.slug}.html">${article.title}</a></h3>
                    <p class="search-result-date">${article.date_formatted}</p>
                    <p class="search-result-snippet">${snippet}</p>
                </div>
            `;
        }).join('');
    }

    searchResults.style.display = 'block';
}

// Event listeners
if (searchInput && searchButton) {
    // Search on button click
    searchButton.addEventListener('click', () => {
        performSearch(searchInput.value);
    });

    // Search on Enter key
    searchInput.addEventListener('keypress', (e) => {
        if (e.key === 'Enter') {
            performSearch(searchInput.value);
        }
    });

    // Live search (debounced)
    let searchTimeout;
    searchInput.addEventListener('input', () => {
        clearTimeout(searchTimeout);
        searchTimeout = setTimeout(() => {
            performSearch(searchInput.value);
        }, 300);
    });

    // Hide results when clicking outside
    document.addEventListener('click', (e) => {
        if (!searchResults.contains(e.target) &&
            e.target !== searchInput &&
            e.target !== searchButton) {
            searchResults.style.display = 'none';
        }
    });
}

// Load search index when page loads
loadSearchIndex();
