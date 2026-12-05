(() => {
  const search = document.querySelector('#book-search');
  if (!search) return;

  const result = document.querySelector('#search-result');
  const sections = [...document.querySelectorAll('.era')];
  const fold = (text) => text.toLowerCase().normalize('NFD')
    .replace(/\p{M}/gu, '')
    .replaceAll('æ', 'ae').replaceAll('œ', 'oe').replaceAll('ø', 'o').replaceAll('ß', 'ss')
    .replace(/[^\p{L}\p{N}]+/gu, ' ').trim();

  const groups = sections.map((section) => ({
    section,
    entries: [...section.querySelectorAll('.book-list li')].map((row) => ({
      row,
      searchText: fold(row.textContent),
    })),
  }));

  function filter() {
    const query = fold(search.value);
    const terms = query ? query.split(' ') : [];
    let matches = 0;
    for (const { section, entries } of groups) {
      let sectionMatches = 0;
      for (const { row, searchText } of entries) {
        row.hidden = !terms.every((term) => searchText.includes(term));
        if (!row.hidden) sectionMatches++;
      }
      section.hidden = sectionMatches === 0;
      matches += sectionMatches;
    }

    result.hidden = terms.length === 0;
    result.textContent = matches === 0 ? 'No matching books.' : `${matches} ${matches === 1 ? 'book' : 'books'} found.`;
  }

  search.addEventListener('input', filter);
  for (const link of document.querySelectorAll('[data-era-link]')) {
    link.addEventListener('click', () => {
      search.value = '';
      filter();
    });
  }
  document.querySelector('#search-box').hidden = false;
  filter();
})();
