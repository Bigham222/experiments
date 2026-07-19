
const politicalKeywords = [
    /trump/i,
    /biden/i,
    /harris/i,
    /congress/i,
    /senate/i,
    /house/i,
    /election/i,
    /campaign/i,
    /vote/i,
    /ballot/i,
    /policy/i,
    /legislation/i,
    /bill/i,
    /government/i,
    /democracy/i,
    /republic/i,
    /debate/i,
    /party/i,
    /liberal/i,
    /conservative/i,
    /progressive/i,
    /moderate/i,
    /bipartisan/i,
    /healthcare/i,
    /economy/i,
    /taxes/i,
    /immigration/i,
    /climate/i,
    /justice/i,
    /"civil rights"/i,
    /"foreign policy"/i,
    /"national security"/i,
    /primary/i,
    /caucus/i,
    /referendum/i,
    /protest/i,
    /rally/i,
    /hearing/i,
    /summit/i,
    /treaty/i,
    /sanctions/i
];

function filterHeadlines() {
    // These selectors are guesses based on common news site structures.
    // Actual Ground News selectors would require direct inspection of the website's DOM.
    const headlineSelectors = [
        "h1", "h2", "h3", "h4", "h5", "h6", // General headline tags
        "a[href*='/article/']", // Links to articles
        "div[class*='headline']", // Divs with 'headline' in their class name
        "p[class*='title']", // Paragraphs with 'title' in their class name
        "span[class*='title']" // Spans with 'title' in their class name
    ];

    headlineSelectors.forEach(selector => {
        document.querySelectorAll(selector).forEach(element => {
            const textContent = element.textContent;
            // Broaden the parent element search to include common news item containers
            const parentElement = element.closest('div.group, div.flex.flex-col.font-normal.gap-\\[8px\\].w-full, article');

            if (parentElement && politicalKeywords.some(regex => regex.test(textContent))) {
                parentElement.style.display = 'none';
                console.log('Hidden political headline:', textContent);
            } else if (politicalKeywords.some(regex => regex.test(textContent))) {
                element.style.display = 'none';
                console.log('Hidden political headline (self):', textContent);
            }
        });
    });
}

// Run the filter initially
filterHeadlines();

// Use a MutationObserver to watch for dynamically loaded content
const observer = new MutationObserver((mutations) => {
    mutations.forEach((mutation) => {
        if (mutation.addedNodes.length > 0) {
            filterHeadlines();
        }
    });
});

// Start observing the document body for changes
observer.observe(document.body, { childList: true, subtree: true });
